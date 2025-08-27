""" Python Script to extract list of unique decoration charges [Run, Setup]"""

import requests
import xml.etree.ElementTree as ET
import json
import time

# Time duration calculator
start = time.time()

# Starline SOAP API config
URL = "https://services.starline.com/ppc/PricingAndConfiguration.svc"
HEADERS = {"Content-Type": "text/xml", "SOAPAction": "getConfigurationAndPricing"}
WS_VERSION = "1.0.0"
WS_ID = "YNotPromos"
WS_PASSWORD = "3B5A3326-AEE1-4592-B686-D5AA453B3701"
PRODUCT_LIST_FILE = "product_ids.txt"

timestamp = time.time()
CHARGES_OUTPUT_FILE = "output/charges_output" + str(timestamp) + ".json"
UNIQUE_CHARGES_LIST = "output/unique_charges" + str(timestamp) + ".txt"

# Read product IDs
with open(PRODUCT_LIST_FILE, "r") as file:
    product_ids = [line.strip() for line in file if line.strip()]


def strip_namespace(tree_elem):
    """Removes namespace from parsed XML tags in-place."""
    for elem in tree_elem.iter():
        if "}" in elem.tag:
            elem.tag = elem.tag.split("}", 1)[1]
    return tree_elem


results = []
setup_charges = []
run_charges = []

for product_id in product_ids:
    print("Request for product: ", product_id) # Log every product ID parsed
    
    time_now = time.time()
    print(f"⏱️ Time: {time_now:.2f} seconds") # Log every product ID parsed
    
    body = f"""<?xml version="1.0" encoding="utf-8"?>
    <soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/"
                      xmlns:pro="http://www.promostandards.org/WSDL/PricingAndConfiguration/1.0.0/"
                      xmlns:shar="http://www.promostandards.org/WSDL/PricingAndConfiguration/1.0.0/SharedObjects/">
      <soapenv:Header/>
      <soapenv:Body>
        <pro:GetConfigurationAndPricingRequest>
          <shar:wsVersion>{WS_VERSION}</shar:wsVersion>
          <shar:id>{WS_ID}</shar:id>
          <shar:password>{WS_PASSWORD}</shar:password>
          <shar:productId>{product_id}</shar:productId>
          <shar:partId></shar:partId>
          <shar:currency>USD</shar:currency>
          <shar:fobId>1</shar:fobId>
          <shar:priceType>Customer</shar:priceType>
          <shar:localizationCountry>US</shar:localizationCountry>
          <shar:localizationLanguage>en</shar:localizationLanguage>
          <shar:configurationType>Decorated</shar:configurationType>
        </pro:GetConfigurationAndPricingRequest>
      </soapenv:Body>
    </soapenv:Envelope>"""

    try:
        res = requests.post(URL, headers=HEADERS, data=body.strip())
        res.raise_for_status()

        # Parse normally, then strip namespaces
        root = ET.fromstring(res.content)
        root = strip_namespace(root)

        # …
        charges = []

        for charge in root.iter("Charge"):
            name = charge.find("chargeName")
            ctype = charge.find("chargeType")
            if name is not None and ctype is not None:
                charges.append((name.text.strip(), ctype.text.strip()))
                
                # Create separate lists of Setup and Run charges
                if "Run" == ctype.text.strip():
                    run_charges.append(name.text.strip())
                if "Setup" == ctype.text.strip():
                    setup_charges.append(name.text.strip())

        # ✨ NEW: keep only unique pairs and convert back to dicts
        unique_charges = [
            {"chargeName": n, "chargeType": t} for n, t in sorted(set(charges))
        ]
        # …

        results.append(
            {
                "product_id": product_id,
                "charges": unique_charges,  # <- use the de-duplicated list here
            }
        )

    except Exception as e:
        print(f"❌ Error with {product_id}: {e}")
        results.append({"product_id": product_id, "charges": [], "error": str(e)})

# Save results
with open(CHARGES_OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(results, file, indent=2)

print("✅ Done. charges_output.json written.")

# Write unique charges to file
def write_list_to_file(file, charges):
    for item in charges:
        file.write(f"{item}\n")

if 0 != len(setup_charges):
    with open(UNIQUE_CHARGES_LIST, "w", encoding="utf-8") as file:
        file.write("Setup Charges:\n")
        write_list_to_file(file, set(setup_charges))
        file.write("\n\nRun Charges:\n")
        write_list_to_file(file, set(run_charges))

end = time.time()
print(f"⏱️ Script completed in {end - start:.2f} seconds")
