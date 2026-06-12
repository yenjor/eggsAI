const express = require('express');
const { getOverview } = require('../services/dashboardService');

const router = express.Router();

router.get('/overview', async (_req, res, next) => {
  try {
    res.json(await getOverview());
  } catch (error) {
    next(error);
  }
});

module.exports = router;
