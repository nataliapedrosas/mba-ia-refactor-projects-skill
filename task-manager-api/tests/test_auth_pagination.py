"""Authentication, response, and pagination regression tests."""

import os
import unittest
from datetime import datetime, timedelta
from types import SimpleNamespace
from unittest.mock import patch

os.environ['DATABASE_URI'] = 'sqlite://'
os.environ['SECRET_KEY'] = 'test-only-signing-key'

from app import create_app
from database import db
from models.task import Task
from models.user import User
from services import report_service
from services.pagination import paginate


class PaginationQuery:
    def paginate(self, page, per_page, error_out):
        self.arguments = (page, per_page, error_out)
        return SimpleNamespace(items=[])


class AuthAndPaginationTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': 'test-only-signing-key',
            'SQLALCHEMY_DATABASE_URI': 'sqlite://',
        })
        self.context = self.app.app_context()
        self.context.push()
        db.create_all()

        self.user = self._create_user('reader@example.test', 'user')
        self.admin = self._create_user('admin@example.test', 'admin')
        for index in range(3):
            db.session.add(Task(
                title=f'Overdue task {index}',
                status='pending',
                priority=3,
                user_id=self.user.id,
                due_date=datetime.utcnow() - timedelta(days=index + 1),
            ))
        db.session.commit()

        self.client = self.app.test_client()
        self.user_headers = self._login(self.user.email)
        self.admin_headers = self._login(self.admin.email)

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()

    def _create_user(self, email, role):
        user = User(name=role.title(), email=email, role=role, active=True)
        user.set_password('test-password-long-enough')
        db.session.add(user)
        db.session.commit()
        return user

    def _login(self, email):
        response = self.client.post('/login', json={
            'email': email,
            'password': 'test-password-long-enough',
        })
        self.assertEqual(response.status_code, 200)
        return {'Authorization': f"Bearer {response.json['token']}"}

    def test_user_and_task_reads_require_authentication(self):
        protected_paths = (
            '/users',
            f'/users/{self.user.id}',
            f'/users/{self.user.id}/tasks',
            '/tasks',
            '/tasks/1',
            '/tasks/search',
            '/tasks/stats',
        )
        for path in protected_paths:
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 401)
                response = self.client.get(path, headers=self.user_headers)
                self.assertIn(response.status_code, (200, 404))

    def test_protected_user_and_task_writes_reject_unauthenticated_requests(self):
        protected_writes = (
            ('PUT', f'/users/{self.user.id}'),
            ('DELETE', f'/users/{self.user.id}'),
            ('POST', '/tasks'),
            ('PUT', '/tasks/1'),
            ('DELETE', '/tasks/1'),
        )
        for method, path in protected_writes:
            with self.subTest(method=method, path=path):
                response = self.client.open(path, method=method, json={})
                self.assertEqual(response.status_code, 401)

    def test_public_user_registration_remains_available(self):
        response = self.client.post('/users', json={
            'name': 'New member',
            'email': 'new-member@example.test',
            'password': 'new-member-password',
            'role': 'admin',
            'active': False,
        })
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json['role'], 'user')
        self.assertTrue(response.json['active'])

    def test_user_cannot_update_another_users_data(self):
        other_user = self._create_user('other@example.test', 'other')

        response = self.client.put(
            f'/users/{other_user.id}',
            headers=self.user_headers,
            json={'name': 'Changed by another user'},
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(db.session.get(User, other_user.id).name, 'Other')

    def test_user_cannot_update_another_users_task(self):
        other_task = Task(
            title='Another users task',
            status='pending',
            priority=3,
            user_id=self.admin.id,
        )
        db.session.add(other_task)
        db.session.commit()

        response = self.client.put(
            f'/tasks/{other_task.id}',
            headers=self.user_headers,
            json={'title': 'Changed by another user'},
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(db.session.get(Task, other_task.id).title, 'Another users task')

    def test_health_root_and_category_read_remain_public(self):
        self.assertEqual(self.client.get('/').status_code, 200)
        self.assertEqual(self.client.get('/health').status_code, 200)
        self.assertEqual(self.client.get('/categories').status_code, 200)

    def test_user_reports_require_admin_authorization(self):
        self.assertEqual(self.client.get('/reports/summary').status_code, 401)
        self.assertEqual(
            self.client.get('/reports/summary', headers=self.user_headers).status_code,
            403,
        )
        self.assertEqual(
            self.client.get('/reports/summary', headers=self.admin_headers).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(f'/reports/user/{self.user.id}', headers=self.admin_headers).status_code,
            200,
        )

    def test_paginated_collections_keep_list_response_shape(self):
        tasks = self.client.get('/tasks?per_page=2', headers=self.user_headers)
        self.assertEqual(tasks.status_code, 200)
        self.assertIsInstance(tasks.json, list)
        self.assertEqual(len(tasks.json), 2)

        second_page = self.client.get('/tasks?page=2&per_page=2', headers=self.user_headers)
        self.assertEqual(len(second_page.json), 1)

        users = self.client.get('/users?per_page=1', headers=self.user_headers)
        self.assertEqual(users.status_code, 200)
        self.assertIsInstance(users.json, list)
        self.assertEqual(len(users.json), 1)

    def test_pagination_clamps_page_size_to_configured_maximum(self):
        query = PaginationQuery()
        paginate(query, page=0, requested_size=10000)
        self.assertEqual(query.arguments, (1, 500, False))

    def test_summary_caps_overdue_tasks_but_keeps_total_count(self):
        with patch.object(report_service, 'MAX_OVERDUE_REPORT_ITEMS', 2):
            response = self.client.get('/reports/summary', headers=self.admin_headers)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['overdue']['count'], 3)
        self.assertIsInstance(response.json['overdue']['tasks'], list)
        self.assertEqual(len(response.json['overdue']['tasks']), 2)

    def test_read_endpoint_statuses_and_response_types(self):
        paths = {
            '/': (dict, None),
            '/health': (dict, None),
            '/tasks': (list, self.user_headers),
            '/tasks/1': (dict, self.user_headers),
            '/tasks/search': (list, self.user_headers),
            '/tasks/stats': (dict, self.user_headers),
            '/users': (list, self.user_headers),
            f'/users/{self.user.id}': (dict, self.user_headers),
            f'/users/{self.user.id}/tasks': (list, self.user_headers),
            '/reports/summary': (dict, self.admin_headers),
            f'/reports/user/{self.user.id}': (dict, self.admin_headers),
            '/categories': (list, None),
        }
        for path, (response_type, headers) in paths.items():
            with self.subTest(path=path):
                response = self.client.get(path, headers=headers or {})
                self.assertEqual(response.status_code, 200)
                self.assertIsInstance(response.json, response_type)


if __name__ == '__main__':
    unittest.main()
