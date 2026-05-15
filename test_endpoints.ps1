$ErrorActionPreference = "Stop"

Write-Host "--- Automated API Test Script ---"
Write-Host "Make sure your Django server is running in another terminal window!`n"

Write-Host "1. Testing Login as Admin..."
$body = @{ username="admin"; password="adminpass123" } | ConvertTo-Json
try {
    $response = Invoke-RestMethod -Uri http://127.0.0.1:8000/api/v1/login/ -Method Post -Body $body -ContentType "application/json"
    $adminToken = $response.access
    Write-Host "Login Successful! Token received.`n" -ForegroundColor Green
} catch {
    Write-Host "Login Failed! Ensure the server is running and the 'admin' user exists." -ForegroundColor Red
    exit
}

Write-Host "2. Creating a new Book..."
$book = @{ title="1984"; author="George Orwell"; isbn="9780451524935"; total_copies=3; available_copies=3 } | ConvertTo-Json
try {
    $newBook = Invoke-RestMethod -Uri http://127.0.0.1:8000/api/v1/books/ -Method Post -Headers @{Authorization="Bearer $adminToken"} -Body $book -ContentType "application/json"
    Write-Host "Book created successfully:" -ForegroundColor Green
    $newBook | Format-List
} catch {
    Write-Host "Failed to create book. It might already exist, or token is invalid." -ForegroundColor Yellow
}

Write-Host "`n3. Searching for the Book..."
try {
    $searchResult = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/books/?search=1984" -Method Get -Headers @{Authorization="Bearer $adminToken"}
    Write-Host "Search Results Found: $($searchResult.count)" -ForegroundColor Green
    $bookId = $searchResult.results[0].id
} catch {
    Write-Host "Search failed." -ForegroundColor Red
    exit
}

Write-Host "`n4. Testing Borrow Logic (Logging in as normal user)..."
try {
    $body = @{ username="testuser"; password="testpass123" } | ConvertTo-Json
    $response = Invoke-RestMethod -Uri http://127.0.0.1:8000/api/v1/login/ -Method Post -Body $body -ContentType "application/json"
    $userToken = $response.access
    
    $borrowResponse = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/borrow/$bookId/" -Method Post -Headers @{Authorization="Bearer $userToken"}
    Write-Host "Book borrowed successfully!" -ForegroundColor Green
} catch {
    Write-Host "Borrow failed. (Did you already borrow it?)" -ForegroundColor Yellow
}

Write-Host "`n5. Testing My Borrows History..."
try {
    $myBorrows = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/my-borrows/" -Method Get -Headers @{Authorization="Bearer $userToken"}
    Write-Host "You currently have $($myBorrows.count) borrow records." -ForegroundColor Green
} catch {
    Write-Host "Failed to retrieve history." -ForegroundColor Red
}

Write-Host "`n6. Testing Return Logic..."
try {
    $returnResponse = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/v1/return/$bookId/" -Method Post -Headers @{Authorization="Bearer $userToken"}
    Write-Host "Book returned successfully!" -ForegroundColor Green
} catch {
    Write-Host "Return failed. (Did you already return it?)" -ForegroundColor Yellow
}

Write-Host "`n--- Tests Complete ---"
