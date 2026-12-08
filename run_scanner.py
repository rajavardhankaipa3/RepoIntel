from backend.analyzer.scanner import RepositoryScanner
scanner = RepositoryScanner("sample_repos/demo_project")
files = scanner.scan()
print("Repository Scan Completed")
print("Total Python Files:", len(files))
for file in files:
    print(file.name)