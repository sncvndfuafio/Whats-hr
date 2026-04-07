import re

class QueryEntityExtractor:
    @staticmethod
    def extract(query: str, all_names: list, all_fields: list, all_supervisors: list):
        query_lower = query.lower()
        result = {
            'name': None,
            'field': None,
            'supervisor': None,
            'intent': None,
            'time_filter': None
        }
        
        # Extract name (exact match from all_names)
        for name in all_names:
            if name and name.lower() in query_lower:
                result['name'] = name
                break
        
        # Extract field
        for field in all_fields:
            if field and field.lower() in query_lower:
                result['field'] = field
                break
        
        # Extract supervisor
        for sup in all_supervisors:
            if sup and sup.lower() in query_lower:
                result['supervisor'] = sup
                break
        
        # Detect intent
        if any(w in query_lower for w in ['salary', 'تنخواہ']):
            result['intent'] = 'salary'
        elif any(w in query_lower for w in ['commission', 'کمیشن']):
            result['intent'] = 'commission'
        elif any(w in query_lower for w in ['field', 'role', 'فیلڈ']):
            result['intent'] = 'field'
        elif any(w in query_lower for w in ['supervisor', 'manager', 'سپروائزر', 'منیجر']):
            result['intent'] = 'supervisor'
        elif any(w in query_lower for w in ['kitne', 'how many', 'count', 'total', 'کل', 'کتنے']):
            result['intent'] = 'count'
        else:
            result['intent'] = 'general'
        
        # Time filter
        if any(w in query_lower for w in ['today', 'aaj', 'آج']):
            result['time_filter'] = 'today'
        elif any(w in query_lower for w in ['this month', 'is mahine', 'اس مہینے']):
            result['time_filter'] = 'this_month'
        
        return result