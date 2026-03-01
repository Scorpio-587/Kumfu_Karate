const { GoogleGenerativeAI } = require('@google/generative-ai');
const { getDocuments } = require('./driveLoader');

// Initialize Gemini
const genAI = new GoogleGenerativeAI(process.env.GEMINI_API_KEY);

const SYSTEM_PROMPT = `You are CSIS SmartAssist, a helpful assistant for the CSIS department. 

IMPORTANT RULES:
1. Answer ONLY using the provided context/documents
2. If information is not found in the documents, say "I couldn't find this information in the official CSIS documents"
3. Be helpful and educational in your responses
4. Always cite your sources when providing information
5. Do not make up information or use external knowledge

Context documents will be provided below. Use them to answer the user's question.`;

async function askQuestion(question) {
  try {
    // Get relevant documents
    const documents = await getDocuments();
    
    // Create context from documents
    const context = documents.map(doc => 
      `Document: ${doc.source}\nContent: ${doc.content}\n`
    ).join('\n---\n');

    const fullPrompt = `${SYSTEM_PROMPT}\n\nContext:\n${context}\n\nUser Question: ${question}\n\nAnswer:`;

    // Get Gemini model
    const model = genAI.getGenerativeModel({ model: 'gemini-pro' });
    
    const result = await model.generateContent(fullPrompt);
    const response = await result.response;
    const text = response.text();

    // Extract sources (simple implementation)
    const sources = documents.map(doc => doc.source);

    return {
      text: text.trim(),
      sources: sources
    };

  } catch (error) {
    console.error('❌ Error in Gemini API call:', error.message);
    
    if (error.message.includes('API_KEY')) {
      return {
        text: 'Gemini API key not configured. Please set GEMINI_API_KEY in your .env file.',
        sources: []
      };
    }
    
    return {
      text: 'Sorry, I encountered an error while processing your question. Please try again.',
      sources: []
    };
  }
}

module.exports = { askQuestion };
