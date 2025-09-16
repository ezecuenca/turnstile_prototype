// Middleware for Face Recognition Mock Server
module.exports = (req, res, next) => {
  // Add CORS headers
  res.header('Access-Control-Allow-Origin', '*');
  res.header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS');
  res.header('Access-Control-Allow-Headers', 'Origin, X-Requested-With, Content-Type, Accept, Authorization');
  
  // Handle preflight requests
  if (req.method === 'OPTIONS') {
    res.sendStatus(200);
    return;
  }
  
  // Mock authentication for /token endpoint
  if (req.path === '/token' && req.method === 'POST') {
    const { username, password } = req.body;
    
    if (username === 'admin' && password === 'admin123') {
      res.json({
        access_token: 'mock_jwt_token_12345',
        token_type: 'bearer'
      });
    } else {
      res.status(401).json({
        detail: 'Incorrect username or password',
        headers: { 'WWW-Authenticate': 'Bearer' }
      });
    }
    return;
  }
  
  // Mock verification endpoint
  if (req.path === '/verify' && req.method === 'POST') {
    const { id_no } = req.body;
    
    // Find user by ID
    const user = require('./db.json').users.find(u => u.id_no === id_no);
    
    if (!user) {
      res.json({ status: 'FAIL_ID_NOT_FOUND' });
      return;
    }
    
    // Mock successful verification
    res.json({
      status: 'SUCCESS',
      user: {
        full_name: user.full_name,
        id_no: user.id_no,
        role: user.role,
        department: user.department,
        image_path: user.image_path,
        folder_name: user.folder_name
      },
      attendance: {
        action: 'TIME IN',
        time: new Date().toLocaleTimeString(),
        date: new Date().toISOString().split('T')[0]
      }
    });
    return;
  }
  
  // Mock ping test
  if (req.path === '/ping_test' && req.method === 'POST') {
    res.json({
      status: 'SUCCESS',
      message: 'Image received successfully by the server.'
    });
    return;
  }
  
  next();
};
