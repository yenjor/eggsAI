const express = require('express');
const { getOverview } = require('../services/dashboardService');
const { getInsights } = require('../services/insightService');

const router = express.Router();

router.get('/insights', async (req, res, next) => {
  try {
    const screen = req.query.screen || 'overview';
    if (screen !== 'overview') {
      return res.status(404).json({ error: 'Only overview AI insights are implemented in this slice.' });
    }
    const context = await getOverview();
    const insights = await getInsights(context);
    res.json({ screen, contextMeta: context.meta, insights });
  } catch (error) {
    next(error);
  }
});

module.exports = router;
