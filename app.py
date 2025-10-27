#!/usr/bin/env python3
""" App to export API Hub to Postman """
#%% Imports
import os
import sys
import subprocess
import json
from urllib.parse import urljoin
import requests
import dotenv

#%% Global prep
dotenv.load_dotenv(override=True)

# Set your organisation or account in API Hub
ORG = os.getenv("API_HUB_ORG", None)
API_HUB_TOKEN = os.getenv("API_HUB_TOKEN", None)
API_HUB_API_LIST_URL = os.getenv("API_HUB_API_LIST_URL", None)
API_HUB_BASE_URL = os.getenv("API_HUB_BASE_URL", "https://api.swaggerhub.com")

# Output folder
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "collections")

#%% FUNCTIONS
def check_env():
    """ Verify the environment variable data is valid """
    if ORG is None:
        print("ERROR: Set environment variable API_HUB_ORG")
        sys.exit(1)
    if API_HUB_TOKEN is None:
        print("ERROR: Set environment variable API_HUB_TOKEN")
        sys.exit(1)
    if API_HUB_API_LIST_URL is None:
        print("ERROR: Set environment variable API_HUB_TOKEN")
        sys.exit(1)

def make_headers():
    """ Simple header generator """
    return {
        "Authorization": f"Bearer {API_HUB_TOKEN}",
        "Accept": "application/json"
    }

def get_swagger_info(api_data):
    """ Get the Info on your collection from Swagger """
    results = []
    for api in api_data:
        swagger_property = [
            prop for prop in api.get("properties",[{}])
                if prop.get("type", "") in ["Swagger"]] #,"X-Domain"]]
        if isinstance(swagger_property, list):
            if len(swagger_property) < 1:
                swagger_property = {}
            else:
                swagger_property = swagger_property[0]
        else:
            print("What is this?")

        url = swagger_property.get("url","")
        if not url:
            print(f"No Swagger url found in {api.get('name','')}")
            continue
        parts = url.split("/")
        org = parts[-3]
        name = api.get("name","Unknown")
        api_name = parts[-2]
        version = parts[-1]
        results.append({"url": url, "name": name, "api": api_name, "version": version, "org":org})
    return results

def list_apis():
    """List all APIs in the organisation."""
    url = API_HUB_API_LIST_URL #urljoin(API_HUB_BASE_URL, f"/apis/{ORG}")
    params = {"sort":"UPDATED","order":"DESC","filter":"user","limit":50}
    apis = []
    while True:
        resp = requests.get(url, headers=make_headers(), params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        items = data.get("apis", []) or data.get("items", [])
        if not items:
            break
        apis.extend(items)
        # handle pagination if provided
        if "nextPage" in data and data["nextPage"]:
            params["page"] += 1
        else:
            break
    # From the apis that are collected, get just the swagger information and url
    results = get_swagger_info(apis)
    return results

def get_swagger(api_url, api_id, version):
    """Retrieve the API definition for a given API and version."""
    url = api_url if api_url else urljoin(API_HUB_BASE_URL, f"/apis/{ORG}/{api_id}/{version}")
    resp = requests.get(url, headers=make_headers(),timeout=30)
    resp.raise_for_status()
    return resp.json()

def convert_to_postman(swagger_filename:str, postman_filename:str)->None:
    """ Execute the converation from swagger to postman """
    # run the npm command to generate the file
    cmd = ["openapi2postmanv2",
           "-s",  os.path.join(OUTPUT_DIR,swagger_filename),
           "-o", os.path.join(OUTPUT_DIR, postman_filename)]
    subprocess.run(cmd, check=True)
    print(f"Saved Postman collection: {os.path.join(OUTPUT_DIR, postman_filename)}")

def main():
    """ The one an donly main """
    check_env()
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    apis = list_apis()
    print(f"Found {len(apis)} APIs in org '{ORG}'")

    for api in apis:
        # Prep values from api block
        api_id = api.get("api",None)
        version = api.get("version")
        title = api.get("name") or api_id
        url = api.get("url","")
        collection_name = f"{title}-{version}"
        postman_filename = f"{collection_name}.postman.json"
        swagger_filename = f"{collection_name}.swagger.json"
        swagger_data = {}

        # Get the swagger data for this collection
        print(f"Processing API {api_id} version {version} (title: {title})")
        try:
            swagger_data= get_swagger(url, api_id, version)
        except requests.HTTPError as e:
            print(f"  ERROR fetching swagger_data: {e}")
            continue # Simply skip the error one, it has been logged

        # Now save swagger
        with open(os.path.join(OUTPUT_DIR, swagger_filename), "w", encoding="utf-8") as f:
            json.dump(swagger_data,f, indent=2)

        # Now convert to Postman
        convert_to_postman(swagger_filename, postman_filename)

#%% Global start
if __name__ == "__main__":
    main()
