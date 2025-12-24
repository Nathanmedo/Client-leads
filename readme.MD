# GET LEADS FROM GOOGLE PLACES

This is a script that uses google places api to get leads of businesses in a specific location with no business website.

## Features

- Get leads of businesses in a specific location with no business website.
- Get leads based on the business type.
- List updates every one hour.

## Getting Started

### Prerequisites

-Create a google console account
-Enable google places api
-Get a google places api key
-Enable google sheets api in google console account
-Create a service account in google console account
-Download the service account key
-Store the service account key but don't push it anywhere
-Create the google sheets "business-types" and "no-website-business-leads"
-Make sure to connect the service account email to both sheets.

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/Nathanmedo/potential-client-script.git
   ```
2. Navigate to the project directory:
   ```bash
   cd potential-client-script
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Create a virtual environment (if needed).
Runpython main.py 
