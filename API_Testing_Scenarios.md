# Face Recognition System - API Testing Scenarios

## 🎯 Activity 1: Postman Collection Testing

### **Scenario 1: Basic Connectivity Test**
**Objective:** Verify API server is running and accessible

**Steps:**
1. Import `Face_Recognition_API_Testing.postman_collection.json`
2. Set environment variables:
   - `base_url`: `http://localhost:8000`
   - `admin_username`: `admin`
   - `admin_password`: `admin123`
   - `test_user_id`: `12345`
3. Run "Health Check" request
4. **Expected Result:** Status 200, response: `{"status": "healthy"}`

### **Scenario 2: Resource Creation (POST)**
**Objective:** Test creating new resources through API

**Steps:**
1. Run "Login - Get Token" to authenticate
2. Run "Ping Test - Image Upload" with test image
3. Run "Verify Entry - Create Attendance Log" with valid user ID
4. **Expected Results:**
   - Token: `{"access_token": "...", "token_type": "bearer"}`
   - Ping: `{"status": "SUCCESS", "message": "Image received..."}`
   - Verify: `{"status": "SUCCESS", "user": {...}, "attendance": {...}}`

### **Scenario 3: Resource Retrieval (GET)**
**Objective:** Test retrieving existing resources

**Steps:**
1. Run "Get All Users"
2. Run "Get Attendance Stats - Today"
3. Run "Get Attendance Stats - Specific Date"
4. Run "Export CSV"
5. **Expected Results:**
   - Users: Array of user objects
   - Stats: `{"total_entries": X, "students_entered": Y, "staff_entered": Z}`
   - CSV: Downloadable file

### **Scenario 4: Error Handling**
**Objective:** Test API error responses

**Steps:**
1. Run "Invalid Login" with wrong credentials
2. Run "Verify with Invalid ID" with non-existent user
3. **Expected Results:**
   - Invalid Login: Status 401, `{"detail": "Incorrect username or password"}`
   - Invalid ID: `{"status": "FAIL_ID_NOT_FOUND"}`

## 🎯 Activity 2: Mock Server Testing

### **Scenario 5: Frontend Mock Testing**
**Objective:** Test frontend against mock server

**Setup:**
```bash
cd mock-server
npm install
npm start
```

**Steps:**
1. Update frontend config to use `http://localhost:3001`
2. Test all frontend features
3. Compare responses with live API
4. **Expected Results:** Frontend works identically with mock data

### **Scenario 6: Contract Testing**
**Objective:** Ensure frontend-backend compatibility

**Steps:**
1. Test frontend with mock server
2. Switch to live API
3. Compare behavior and responses
4. **Expected Results:** Identical functionality between mock and live

## 🎯 Activity 3: Discussion Points

### **Problems Detected:**

#### **1. Image Upload Issues**
- **Problem:** Large image files may timeout
- **Detection:** Monitor response times in Postman
- **Solution:** Implement file size limits and compression

#### **2. Authentication Token Management**
- **Problem:** Tokens expire without proper handling
- **Detection:** 401 errors after token expiration
- **Solution:** Implement token refresh mechanism

#### **3. Database Connection Issues**
- **Problem:** Slow queries affect response times
- **Detection:** High latency in GET requests
- **Solution:** Add database indexing and connection pooling

#### **4. CORS Configuration**
- **Problem:** Frontend can't access API from different origins
- **Detection:** CORS errors in browser console
- **Solution:** Proper CORS middleware configuration

#### **5. Face Recognition Accuracy**
- **Problem:** False positives/negatives in verification
- **Detection:** Mismatch between ID and face recognition
- **Solution:** Adjust recognition thresholds and improve training data

### **Contract Testing Benefits:**

#### **1. API Versioning**
- **Benefit:** Catch breaking changes before deployment
- **Implementation:** Version your API endpoints
- **Example:** `/api/v1/verify` vs `/api/v2/verify`

#### **2. Data Validation**
- **Benefit:** Ensure data consistency across environments
- **Implementation:** Validate request/response schemas
- **Example:** User object structure validation

#### **3. Error Handling**
- **Benefit:** Consistent error responses
- **Implementation:** Standardized error codes and messages
- **Example:** All 404 errors return same format

#### **4. Performance Monitoring**
- **Benefit:** Identify slow endpoints early
- **Implementation:** Response time monitoring
- **Example:** Alert if response > 2 seconds

## 📊 **Testing Checklist**

### **Postman Collection Tests:**
- [ ] Health check returns 200
- [ ] Authentication works with valid credentials
- [ ] Image upload succeeds
- [ ] Face verification creates attendance log
- [ ] User retrieval returns correct data
- [ ] Attendance stats are accurate
- [ ] CSV export works
- [ ] Error handling works for invalid inputs

### **Mock Server Tests:**
- [ ] Mock server starts successfully
- [ ] All endpoints return expected data
- [ ] Frontend works with mock server
- [ ] Mock responses match live API structure
- [ ] Authentication simulation works

### **Contract Testing:**
- [ ] Frontend works with both mock and live API
- [ ] Response formats are identical
- [ ] Error handling is consistent
- [ ] Performance is acceptable
- [ ] Data validation works correctly

## 🚀 **Next Steps**

1. **Run all test scenarios** using the provided Postman collection
2. **Set up mock server** for frontend development
3. **Implement contract testing** in your CI/CD pipeline
4. **Monitor API performance** in production
5. **Document any issues** found during testing

## 📝 **Test Results Template**

```
Test Date: ___________
Tester: ___________

Postman Tests:
- Health Check: [ ] Pass [ ] Fail
- Authentication: [ ] Pass [ ] Fail
- Image Upload: [ ] Pass [ ] Fail
- Face Verification: [ ] Pass [ ] Fail
- Data Retrieval: [ ] Pass [ ] Fail
- Error Handling: [ ] Pass [ ] Fail

Mock Server Tests:
- Server Startup: [ ] Pass [ ] Fail
- Frontend Integration: [ ] Pass [ ] Fail
- Contract Testing: [ ] Pass [ ] Fail

Issues Found:
1. ________________
2. ________________
3. ________________

Recommendations:
1. ________________
2. ________________
3. ________________
```
