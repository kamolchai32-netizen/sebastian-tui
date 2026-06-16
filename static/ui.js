
const socket = io();
socket.on('status', (data) => console.log('Sebastian Hub:', data));
