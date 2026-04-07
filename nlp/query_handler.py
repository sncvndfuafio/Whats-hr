import logging
from typing import List, Dict
from .query_ai_parser import parse_query

logger = logging.getLogger(__name__)

class QueryHandler:
    def __init__(self, data: List[Dict[str, str]]):
        self.data = data

    def answer(self, query: str) -> str:
        if not query:
            return "Please ask a clear question."

        extracted = parse_query(query)
        logger.debug(f"AI extracted: {extracted}")
        if not extracted:
            return "Please ask clearly (name, field, supervisor, salary, etc.)"

        intent = extracted.get('intent')
        name = extracted.get('name')
        supervisor = extracted.get('supervisor')
        field = extracted.get('field')
        time_filter = extracted.get('time', 'none')

        # Apply filters
        filtered = self.data
        if name:
            filtered = [r for r in filtered if r.get('Name') == name]
        if supervisor:
            filtered = [r for r in filtered if r.get('Supervisor') == supervisor]
        if field:
            filtered = [r for r in filtered if r.get('Field') == field]

        # Time filter
        if time_filter == 'today':
            from datetime import datetime
            today_str = datetime.now().strftime('%Y-%m-%d')
            filtered = [r for r in filtered if r.get('Registration Date') == today_str]

        logger.debug(f"Intent: {intent}, Name: {name}, Filtered count: {len(filtered)}")

        # Answer based on intent
        if intent == 'count':
            count = len(filtered)
            if count == 0:
                if name:
                    return f"{name} ka koi record nahi mila."
                if supervisor:
                    return f"{supervisor} ke under koi candidate nahi hai."
                if field:
                    return f"{field} field mein koi candidate nahi hai."
                if time_filter == 'today':
                    return "Aaj koi candidate register nahi hua."
                return "Koi candidate nahi mila."
            else:
                if name:
                    return f"{name} ke {count} record{' hain' if count != 1 else ' hai'}."
                if supervisor:
                    return f"{supervisor} ke under {count} candidate{' hain' if count != 1 else ' hai'}."
                if field:
                    return f"{field} field mein {count} candidate{' hain' if count != 1 else ' hai'}."
                if time_filter == 'today':
                    return f"Aaj {count} candidate{' hain' if count != 1 else ' hai'}."
                return f"Total {count} candidate{' hain' if count != 1 else ' hai'}."

        elif intent == 'salary':
            if not name:
                return "Kiska salary pooch rahe hain? Name bataen."
            if not filtered:
                return f"{name} ka koi record nahi mila."
            record = filtered[0]
            # Find salary column (case-insensitive)
            salary = None
            for key, val in record.items():
                if 'salary' in key.lower():
                    salary = val
                    break
            if salary:
                return f"{name} ki salary {salary} hai."
            else:
                return f"{name} ki salary available nahi hai."

        elif intent == 'commission':
            if not name:
                return "Kiska commission pooch rahe hain? Name bataen."
            if not filtered:
                return f"{name} ka koi record nahi mila."
            record = filtered[0]
            commission = None
            for key, val in record.items():
                if 'commission' in key.lower():
                    commission = val
                    break
            if commission:
                return f"{name} ka commission {commission} hai."
            else:
                return f"{name} ka commission available nahi hai."

        elif intent == 'field':
            if name:
                if not filtered:
                    return f"{name} ka koi record nahi mila."
                field_val = filtered[0].get('Field')
                return f"{name} {field_val} field mein hai." if field_val else f"{name} ka field available nahi hai."
            else:
                return "Kiska field pooch rahe hain? Name bataen."

        elif intent == 'supervisor':
            if name:
                if not filtered:
                    return f"{name} ka koi record nahi mila."
                sup = filtered[0].get('Supervisor')
                return f"{name} ka supervisor {sup} hai." if sup else f"{name} ka supervisor available nahi hai."
            elif supervisor:
                count = len(filtered)
                if count == 0:
                    return f"{supervisor} ke under koi candidate nahi hai."
                return f"{supervisor} ke under {count} candidate{' hain' if count != 1 else ' hai'}."
            else:
                return "Kiska supervisor pooch rahe hain? Name bataen."

        else:
            # General info
            if name and filtered:
                record = filtered[0]
                fld = record.get('Field', 'unknown')
                sup = record.get('Supervisor', 'unknown')
                salary = record.get('Salary')
                commission = record.get('Commission')
                join_date = record.get('Joining Date', 'unknown')
                details = f"{name} {fld} field mein hai, supervisor {sup} hai."
                if salary:
                    details += f" Salary {salary} hai."
                if commission:
                    details += f" Commission {commission} hai."
                if join_date != "unknown":
                    details += f" Joining date {join_date} hai."
                return details
            else:
                return "Please ask a specific question about candidates, salary, commission, field, or supervisor."