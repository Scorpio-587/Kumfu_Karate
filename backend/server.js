const express = require('express');
const cors = require('cors');
const dotenv = require('dotenv');
const path = require('path');

dotenv.config();

const app = express();
const PORT = process.env.PORT || 3001;

app.use(cors());
app.use(express.json());

// Import modules
const { askQuestion } = require('./geminiClient');
const { getDocuments } = require('./driveLoader');

// Health check
app.get('/health', (req, res) => {
  res.json({ status: 'Backend running', timestamp: new Date().toISOString() });
});

// Main chat endpoint
app.post('/ask', async (req, res) => {
  try {
    const { question } = req.body;
    
    if (!question) {
      return res.status(400).json({ error: 'Question is required' });
    }

    console.log('Question received:', question);
    
    // Get answer from Gemini
    const answer = await askQuestion(question);
    
    res.json({
      answer: answer.text,
      sources: answer.sources || []
    });
    
  } catch (error) {
    console.error('Error in /ask:', error);
    res.status(500).json({ error: 'Internal server error' });
  }
});

// Serve static files from parent directory
app.use(express.static(path.join(__dirname, '..')));

app.listen(PORT, () => {
  console.log(`🚀 Backend server running on http://localhost:${PORT}`);
  console.log(`📡 Chat endpoint: http://localhost:${PORT}/ask`);
  console.log(`🏥 Health check: http://localhost:${PORT}/health`);
});
