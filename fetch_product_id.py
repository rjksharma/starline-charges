import requests
import xml.etree.ElementTree as ET

# Endpoint URL
url = "https://services.starline.com/CustomerProductDataService/CustomerProductDataServiceV2.svc"

# SOAP XML body for GetProductSellableRequest
soap_body = """
<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/"
                  xmlns:pro="http://www.promostandards.org/WSDL/ProductDataService/2.0.0/"
                  xmlns:shar="http://www.promostandards.org/WSDL/ProductDataService/2.0.0/SharedObjects/">
    <soapenv:Header/>
    <soapenv:Body>
        <pro:GetProductSellableRequest>
            <shar:wsVersion>2.0.0</shar:wsVersion>
            <shar:id>YNotPromos</shar:id>
            <shar:password>3B5A3326-AEE1-4592-B686-D5AA453B3701</shar:password>
            <shar:localizationCountry>US</shar:localizationCountry>
            <shar:localizationLanguage>en</shar:localizationLanguage>
            <shar:isSellable>true</shar:isSellable>
        </pro:GetProductSellableRequest>
    </soapenv:Body>
</soapenv:Envelope>
"""

# Headers for SOAP request
headers = {
    "Content-Type": "text/xml",
    "SOAPAction": "getProductSellable"
}

# Send the SOAP request
response = requests.post(url, data=soap_body.strip(), headers=headers)

# Check response
if response.status_code == 200:
    # Parse the XML response
    root = ET.fromstring(response.content)

    # Extract product IDs (adjust if needed based on actual response XML)
    namespaces = {
        'soap': 'http://schemas.xmlsoap.org/soap/envelope/',
        'shar': 'http://www.promostandards.org/WSDL/ProductDataService/2.0.0/SharedObjects/'
    }

    product_ids = set()
    for elem in root.findall('.//shar:productId', namespaces):
        product_ids.add(elem.text.strip())

    print(f"✅ Found {len(product_ids)} product IDs")
    for pid in sorted(product_ids):
        with open("product_ids.txt", "w") as f:
            for pid in sorted(product_ids):
                f.write(f"{pid}\n")

else:
    print(f"❌ Failed to fetch data: {response.status_code}")
    print(response.text)
