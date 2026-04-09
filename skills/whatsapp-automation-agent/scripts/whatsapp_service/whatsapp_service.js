// whatsapp_service.js

const { Client, LocalAuth } = require('whatsapp-web.js');
const qrcode = require('qrcode-terminal');

// --- Configuration ---
const SESSION_FILE_PATH = './session.json'; // Path to store session data

// Initialize WhatsApp client
const client = new Client({
    authStrategy: new LocalAuth({
        dataPath: "./session-data" // Directory to store session data
    })
});

// --- Event Listeners ---

client.on('qr', (qr) => {
    // Generate and scan this code with your phone
    console.log('QR RECEIVED', qr);
    qrcode.generate(qr, {small: true});
});

client.on('authenticated', () => {
    console.log('AUTHENTICATED');
    // Session data is saved automatically with LocalAuth
});

client.on('auth_failure', msg => {
    // Fired if the session is invalid
    console.error('AUTHENTICATION FAILURE', msg);
});

client.on('ready', () => {
    console.log('WHATSAPP CLIENT IS READY!');
});

client.on('message', async (msg) => {
    console.log('MESSAGE RECEIVED', msg.body);

    // Basic command handling (v1.0 focus)
    if (msg.body.startsWith('!send')) {
        const parts = msg.body.split(' ');
        if (parts.length >= 3) {
            const contactIdentifier = parts[1]; // Name or number
            const messageText = parts.slice(2).join(' ');

            // TODO: Implement contact resolution logic here
            // For now, assume a direct number or a very basic name match
            // In v1.0, we only need to send text messages
            try {
                // await client.sendMessage(<chatId>, messageText); // Need chatId
                console.log(\`Simulating sending message to ${contactIdentifier}: ${messageText}\`);
                // Replace with actual client.sendMessage when contact resolution is done
            } catch (error) {
                console.error('Error sending message:', error);
            }
        } else {
            msg.reply('Usage: !send <contact_identifier> <message>');
        }
    } else if (msg.body.toLowerCase() === 'ping') {
        msg.reply('pong!');
    }
});

// --- Exposed Functions (for OpenClaw skill wrapper) ---

// Function to send a message
async function sendMessage(contactIdentifier, messageText) {
    try {
        // TODO: Implement robust contact resolution (name -> chatId)
        // For v1.0, we might just try sending to the identifier directly if it's a number
        // Or, in a more advanced version, query client.getChats() and find the contact
        console.log(\`Attempting to send message to: ${contactIdentifier}\`);
        
        // Placeholder: In a real scenario, you'd find the chat ID first.
        // Example: const chat = await client.getChatById(contactIdentifier); await chat.sendMessage(messageText);
        // For now, we'll just log that we would send it.
        console.log(\`[SIMULATED] Sending "${messageText}" to ${contactIdentifier}\`);
        return { success: true, message: 'Message simulated successfully.' };
    } catch (error) {
        console.error('Error in sendMessage function:', error);
        return { success: false, message: error.message };
    }
}

// Function to get chat list (as a proxy for contacts)
async function getChats() {
    try {
        console.log('Fetching chat list...');
        // This is a simplified example. You might want to filter/format this.
        const chats = await client.getChats();
        console.log(\`Fetched ${chats.length} chats.\`);
        // Return a simplified list for the OpenClaw skill
        return { success: true, data: chats.map(chat => ({ id: chat.id._serialized, name: chat.name || chat.id._serialized, isGroup: chat.isGroup })) };
    } catch (error) {
        console.error('Error in getChats function:', error);
        return { success: false, message: error.message };
    }
}

// --- Initialization ---
// Start the client
client.initialize();

// Export functions for OpenClaw skill wrapper to use
module.exports = {
    sendMessage,
    getChats
    // Add other functions as needed (e.g., receiveMessage handler)
};

console.log('WhatsApp service initialized. Waiting for client to be ready...');
