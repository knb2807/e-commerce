# Engineering Log: Infrastructure Troubleshooting & Resolutions

This log documents the real-world operational errors encountered during the compilation, orchestration, and validation of the asynchronous e-commerce pipeline, along with their diagnostic solutions.

## 💾 1. Jenkins Groovy Syntax Error (Plugin Absence)
* **Symptom:** The Jenkins pipeline crashed during initialization with the error: `WorkflowScript: 13: Invalid option type "ansiColor". Valid option types...`
* **Root Cause:** The `Jenkinsfile` utilized the programmatic `ansiColor('xterm')` configuration block to parse colored logs, but the foundational **AnsiColor Plugin** was missing on the primary Jenkins automation server.
* **Resolution:** Navigated to `Manage Jenkins` ➔ `Plugins` ➔ `Available Plugins`, installed the missing `AnsiColor` dependency, and re-executed the build.

## 📁 2. Docker Context Layer Compilation Failure
* **Symptom:** Jenkins build engine crashed during execution throwing: `unable to prepare context: unable to evaluate symlinks in Dockerfile path: lstat ... /app/Dockerfile: no such file or directory`
* **Root Cause:** The pipeline script attempted to change directories into a nested subdirectory wrapper (`dir('app')`), but all project architecture blueprints were maintained cleanly at the root repository layout level.
* **Resolution:** Refactored the `Docker Compilation Engine` stage within the `Jenkinsfile` to remove the directory switching wrap, pointing the context build natively to the current workspace root (`.`).

## ☸️ 3. Kubernetes Strict Manifest Validation Error
* **Symptom:** The rollout failed with: `strict decoding error: unknown field "spec.template.spec.containers[0].environment"`
* **Root Cause:** The API and worker deployment definitions contained a syntax error. The manifest specified `environment:` as an instantiation map for container variables, which is rejected by the strict schemas of the Kubernetes api-server.
* **Resolution:** Modified `k8s/deployment.yaml`, converting all structural variable injection block headings to the standard native format: `env:`.

## 🌐 4. HTTP 405 Method Not Allowed
* **Symptom:** Sending web traffic to the application endpoint returned an `HTTP 405` error response.
* **Root Cause:** Web traffic requests were being directed incorrectly to the application's base directory URL (`/`) using browser `GET` operations instead of explicitly targetting the designated endpoint with a `POST` method.
* **Resolution:** Corrected the client request path to explicitly hit the sub-route `/checkout` and passed the required payload mapping using an explicit JSON body.

## ☁️ 5. AWS Cloud Provider Namespace Reference Error
* **Symptom:** Background processing threads caught an exception: `S3 Storage Failure: An error occurred (NoSuchBucket) when calling the PutObject operation`
* **Root Cause:** The default pipeline settings utilized a placeholder string (`my-company-ecommerce-lake`) for cloud tracking storage. Because Amazon S3 namespace allocations require global uniqueness, the resource was unreachable or non-existent in the target region.
* **Resolution:** Provisioned a globally unique bucket named `balaji-ecommerce-data-lake-2026` via the AWS Management Console and matched this exact name inside the worker container configurations in `k8s/deployment.yaml`.
