# SwaggerHub → Postman Collection Converter

This repository contains a Python application (`app.py`) that automatically retrieves all API definitions from a **Swagger API Hub organization** and converts them into **Postman collections**.

The process works by using the **SwaggerHub API** to list, download, and **postmanlabs CLI*** convert all OpenAPI/Swagger specifications within your organization into Postman-compatible JSON files.

---

## 🚀 Features

- Fetch all APIs from a SwaggerHub organization  
- Automatically download each API specification (`.swagger.json`)  
- Convert each downloaded spec to Postman collection format (`.postman.json`)  
- Supports authentication via API tokens  
- Organized output in a configurable directory  
- `.env` support for flexible configuration  

---

## 🧩 How It Works

1. The script calls the SwaggerHub API endpoint to retrieve a list of API specifications for your organization: 
   ```
   https://app.swaggerhub.com/apiproxy/specs
   ```
 

2. For each API entry returned in that list:
- The script constructs a download URL using the SwaggerHub API pattern:
  ```
  https://api.swaggerhub.com/apis/{organization}/{apiName}/{version}
  ```
- It downloads the corresponding Swagger/OpenAPI JSON and saves it locally using the filename format:
  ```
  {collectionName}_{version}.swagger.json
  ```

3. After the spec file is downloaded, the script invokes the Node.js tool `openapi2postmanv2` to convert the saved Swagger/OpenAPI JSON into a Postman collection JSON file. The command used for conversion (example) is:
    ```
    openapi2postmanv2 -s {collectionName}{version}.swagger.json -o {collectionName}{version}.postman.json -p
    ```
    - `-s` specifies the input spec file
    - `-o` specifies the output Postman collection file
    - `-p` generates human readable json

4. All resulting files are placed under the configured output directory (`OUTPUT_DIR`), one pair of files per API version:
- `{collectionName}_{version}.swagger.json`
- `{collectionName}_{version}.postman.json`

---

## ⚙️ Configuration

The app can be configured via a `.env` file placed in the repository root or by exporting environment variables.

Example `.env` values:

```bash
API_HUB_ORG="[YOUR_SWAGGER_ORG]"
API_HUB_TOKEN="[YOUR_SWAGGER_API_KEY]"
API_HUB_BASE_URL="https://api.swaggerhub.com"   # or your custom endpoint
API_HUB_API_LIST_URL="https://app.swaggerhub.com/apiproxy/specs"
OUTPUT_DIR="./collections"
```

---

## 📦 Requirements

Python 3.8+
(Please note, all commandlines assume current python aliases point to python3/pip3, rather than call them explicitly)

Node.js (for openapi2postmanv2)

I would recommend creating a python virtual environment (required on linux)
```bash
python -m venv .venv
```

Python dependencies listed in requirements.txt (e.g., requests, python-dotenv if used)

Install Python requirements:
``` bash
pip install -r requirements.txt
```

Install the Postman converter (example is global):
``` bash
npm install -g openapi-to-postmanv2
```

---

## ▶️ Usage

Create a .env file using the values shown above (or export the variables into your environment).

Ensure openapi2postmanv2 is installed and available in your PATH.

Run the script:
``` bash
python app.py
```
The script will:
- Fetch the API list from API_HUB_API_LIST_URL
- Download each API spec from the SwaggerHub API (API_HUB_BASE_URL)
- Save {collectionName}_{version}.swagger.json for each spec
- Convert each spec into {collectionName}_{version}.postman.json using openapi2postmanv2
- Save results under OUTPUT_DIR

---

## 📁 Example Output Structure
``` 
collections/
├── firstTry_1.0.0.swagger.json
├── firstTry_1.0.0.postman.json
├── myAPI_2.1.0.swagger.json
└── myAPI_2.1.0.postman.json
```

---

## 🧠 Notes
- The script uses the SwaggerHub API endpoints; make sure your token has read access for the organization.
- SwaggerHub may impose rate limits; if you have many APIs or versions, consider adding retries, backoff, or pausing between requests.
- Conversion quality depends on the OpenAPI/Swagger features used in your specs; complex or vendor-specific constructs may require manual adjustments to the Postman collections.
- The conversion step uses the Postman openapi-to-postman tool; consult its documentation for flags to handle special cases.

---

## 🛠️ Troubleshooting

Common issues and solutions:
|Issue | Solution|
|------|---------|
|401 Unauthorized | Verify API_HUB_TOKEN and API_HUB_ORG values in .env or environment variables.|
|command not found: openapi2postmanv2 | Install openapi-to-postmanv2 globally or call the local binary in node_modules/.bin. Ensure Node.js is installed.|
|Timeouts / rate limits | Add retry/backoff logic and check SwaggerHub plan limits.|
|Invalid Postman output | Inspect the downloaded {collectionName}_{version}.swagger.json and validate it with an OpenAPI validator; adjust conversion flags if needed.|
|Incompatible json | Manually import into Postman (update script to skip the problem file), you can try to review the swagger to identify the incompatability with commandline|

---

## 🧾 License

GNU General Public License v3.0 © 2025

---

## 🧑‍💻 Author

Developed by Roy Folkker
