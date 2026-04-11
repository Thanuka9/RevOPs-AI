import os
import httpx
from typing import List, Dict

MONDAY_API_URL = "https://api.monday.com/v2"

async def fetch_board_data(board_id: str) -> List[Dict]:
    """
    Fetches operational data from a Monday.com board using GraphQL.
    """
    token = os.environ.get("MONDAY_API_TOKEN")
    if not token:
        # Fallback mock for local development and demo
        return [
            {"patient_id": "PT-8831", "service_date": "2026-03-12", "billed_amount": 3200.50, "status": "Ready"},
            {"patient_id": "PT-9042", "service_date": "2026-03-15", "billed_amount": 1450.00, "status": "Pending"},
            {"patient_id": "PT-7720", "service_date": "2026-03-18", "billed_amount": 980.0, "status": "Reviewing"},
            {"patient_id": "PT-5561", "service_date": "2026-03-22", "billed_amount": 4200.0, "status": "Denied"}
        ]


    headers = {
        "Authorization": token,
        "API-Version": "2023-10"
    }

    query = f"""
    query {{
        boards(ids: [{board_id}]) {{
            items_page {{
                items {{
                    id
                    name
                    column_values {{
                        id
                        text
                    }}
                }}
            }}
        }}
    }}
    """
    
    async with httpx.AsyncClient() as client:
        response = await client.post(MONDAY_API_URL, headers=headers, json={"query": query})
        response.raise_for_status()
        data = response.json()
        
        # Parse Monday.com's specific format into our generic structure
        items = data.get("data", {}).get("boards", [{}])[0].get("items_page", {}).get("items", [])
        
        parsed_records = []
        for item in items:
            record = {"patient_id": item.get("name")}  # Item name can act as patient ID
            for col in item.get("column_values", []):
                col_id = col.get("id")
                text_val = col.get("text")
                # Using example column IDs
                if col_id in ["date4", "date"]: 
                    record["service_date"] = text_val
                elif col_id in ["numbers", "numeric"]:
                    try:
                        record["billed_amount"] = float(text_val) if text_val else None
                    except ValueError:
                        record["billed_amount"] = None
                elif "status" in col_id:
                    record["status"] = text_val
            parsed_records.append(record)
            
        return parsed_records
