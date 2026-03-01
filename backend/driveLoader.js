const { google } = require('googleapis');
const fs = require('fs');
const path = require('path');

// Load service account credentials
const KEY_FILE = path.join(__dirname, '../keys/service-account.json');

let drive;

function initDrive() {
  try {
    const auth = new google.auth.GoogleAuth({
      keyFile: KEY_FILE,
      scopes: ['https://www.googleapis.com/auth/drive.readonly']
    });

    drive = google.drive({ version: 'v3', auth });
    console.log('✅ Google Drive API initialized');
  } catch (error) {
    console.error('❌ Failed to initialize Drive API:', error.message);
  }
}

async function getDocuments() {
  if (!drive) {
    initDrive();
  }

  try {
    const response = await drive.files.list({
      q: "trashed=false",
      fields: 'files(id, name, mimeType, webViewLink)',
      pageSize: 100
    });

    const files = response.data.files;
    console.log(`📁 Found ${files.length} files in Drive`);

    // For now, return mock data until we set up proper Drive access
    return [
      {
        id: 'mock1',
        name: 'CSIS Department Handbook 2024',
        content: 'The CSIS department offers various programs including B.E. in Computer Science, Information Technology, and Electronics. The department has state-of-the-art laboratories with modern equipment.',
        source: 'CSIS Department Handbook 2024'
      },
      {
        id: 'mock2', 
        name: 'Lab Safety Guidelines',
        content: 'All students must follow lab safety protocols. No food or drinks allowed in labs. Proper footwear required. Emergency exits are located at the north and south ends of each lab.',
        source: 'Lab Safety Guidelines'
      },
      {
        id: 'mock3',
        name: 'Academic Calendar 2024-25',
        content: 'Semester 1: August to December 2024. Semester 2: January to May 2025. Final examinations: December 2024 and May 2025.',
        source: 'Academic Calendar 2024-25'
      }
    ];

  } catch (error) {
    console.error('❌ Error fetching Drive files:', error.message);
    return [];
  }
}

module.exports = { getDocuments, initDrive };
