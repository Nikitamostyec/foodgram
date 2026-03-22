$ErrorActionPreference = "Stop"

Write-Host "== Reset DB for Postman =="
Push-Location ".\\backend"
try {
  & .\\venv\\Scripts\\python.exe manage.py reset_postman 2>&1 | Write-Host
  if ($LASTEXITCODE -ne 0) {
    throw "manage.py reset_postman failed (exit $LASTEXITCODE)"
  }

  Write-Host "== Run Newman collection =="
  npx newman run ..\\postman_collection\\foodgram.postman_collection.json `
    -r json --reporter-json-export ..\\diploma.postman_test_run.json
  $newmanExit = $LASTEXITCODE

  # Сводка проваленных assert'ов — смотреть ошибки здесь (UTF-8 BOM для Блокнота/Excel)
  Write-Host "== Analyze failures -> diploma.postman_failures_utf8_bom.txt =="
  & .\\venv\\Scripts\\python.exe analyze_postman_failures.py 2>&1 | Write-Host
  Write-Host "Ошибки тестов: ..\\diploma.postman_failures_utf8_bom.txt"

  if ($newmanExit -ne 0) {
    throw "newman failed (exit $newmanExit)"
  }
}
finally {
  Pop-Location
}

