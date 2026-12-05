const express = require('express');
const config = require('./config');
const { createDatabase, initializeDatabase } = require('./database');
const createRoutes = require('./routes');
const { createControllers } = require('./controllers');
const { createServices } = require('./services');
const { createModels } = require('./models');
const logger = require('./utils/logger');

async function createApp() {
    const db = createDatabase();
    await initializeDatabase(db);

    const models = createModels(db);
    const services = createServices(models, db);
    const controllers = createControllers(services);

    const app = express();
    app.use(express.json());
    app.use(createRoutes(controllers));
    app.use((err, req, res, next) => {
        if (res.headersSent) return next(err);
        if (err.safeResponse) return res.status(err.status).send(err.message);
        if (err.status === 400) return res.status(400).send('Bad Request');
        logger.error('Erro inesperado ao processar requisição');
        return res.status(500).send('Erro interno do servidor');
    });
    app.locals.db = db;
    return app;
}

if (require.main === module) {
    createApp().then((app) => {
        app.listen(config.port, () => logger.info(`LMS rodando na porta ${config.port}`));
    }).catch((err) => {
        logger.error(`Falha ao iniciar aplicação: ${err.message}`);
        process.exitCode = 1;
    });
}

module.exports = { createApp };
