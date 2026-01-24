from logging import Logger
from .BaseController import BaseController
from typing import Dict, List
import re
from models.db_schemes.minirag.schemes import DataChunk
# from models.enumrations.QueryEnum import QueryEnum

class TextSpliterController(BaseController):
    def __init__(self):
        super().__init__()
        # programes names patterns
        self.programs_sections = {
            'البرنامج الأول': r'البرنامج الأول - للسيارات التي تعمل بالنزين - مع تحمل توكيل',
            'البرنامج الثاني': r'البرنامج الثاني - للسيارات التي تعمل بالنزين - لا يتحمل توكيل',
            'السيارات الكهربائية ': r'تأمين السيارات الكهربائية',
            'أسعار خاصة': r'الأسعار الخاصة ببعض الماركات',
        }
        
        # Map sections to fuel types
        self.section_to_fuel = {
            'البرنامج الأول': 'benzene',
            'البرنامج الثاني': 'benzene',
            'السيارات الكهربائية ': 'electric',
            'أسعار خاصة': None  # Special prices can apply to any fuel type
        }
        
        # Patterns to extract price ranges
        self.price_pattern = r'(?:من|حتى|إلى)\s+(\d+(?:,\d+)*)(?:\s+(?:إلى|-)\s+(\d+(?:,\d+)*))?\s+جنيه'
        
        self.logger = Logger("uvicorn")
    
    def extract_car_fuel_type(self, text: str) -> str:
        """
        Extract car fuel type from Arabic text
        Returns: 'benzene', 'electric', or None if not found
        """
        text_lower = text.lower()
        
        # Check for electric keywords
        electric_keywords = ['كهربائي', 'كهربائية', 'electric', 'كهرباء','بالكهرباء']
        for keyword in electric_keywords:
            if keyword in text_lower:
                return 'electric'
        
        # Check for benzene keywords
        benzene_keywords = ['نزين', 'بنزين', 'benzine', 'بنزينية', 'بالبنزين']
        for keyword in benzene_keywords:
            if keyword in text_lower:
                return 'benzene'
        
        return None
    
    def extract_price_range(self, text: str) -> Dict:
        """
        Extract price range information from tier text
        Format: "من 600,001 إلى 1,000,000 جنيه" or "حتى 600,000 جنيه"
        Also supports: "until X" or any explicit price numbers
        
        Returns:
            Dict with min_value, max_value, midpoint
        """
        price_info = {
            "min_value": None,
            "max_value": None,
            "midpoint": None
        }
        
        # Pattern 1: "من NUMBER إلى NUMBER" or "حتى NUMBER"
        match = re.search(r'(?:من\s+(\d+(?:,\d+)*)\s+إلى\s+(\d+(?:,\d+)*)|حتى\s+(\d+(?:,\d+)*))', text, re.IGNORECASE)
        
        if match:
            if match.group(1) and match.group(2):
                # Range format: من X إلى Y
                min_val = int(match.group(1).replace(',', ''))
                max_val = int(match.group(2).replace(',', ''))
                price_info["min_value"] = min_val
                price_info["max_value"] = max_val
                price_info["midpoint"] = (min_val + max_val) // 2
            elif match.group(3):
                # Single value format: حتى X
                max_val = int(match.group(3).replace(',', ''))
                price_info["max_value"] = max_val
                price_info["midpoint"] = max_val // 2
            return price_info
        
        # Pattern 2: Look for "-" or "–" or "إلى" with numbers (for cases like "600,000 - 1,000,000")
        match = re.search(r'(\d+(?:,\d+)*)\s*(?:-|–|إلى)\s*(\d+(?:,\d+)*)', text)
        if match:
            min_val = int(match.group(1).replace(',', ''))
            max_val = int(match.group(2).replace(',', ''))
            price_info["min_value"] = min_val
            price_info["max_value"] = max_val
            price_info["midpoint"] = (min_val + max_val) // 2
            return price_info
        
        # Pattern 3: Extract up to X (maximum price)
        match = re.search(r'(?:up to|حتى|أقل من)\s+(\d+(?:,\d+)*)', text, re.IGNORECASE)
        if match:
            max_val = int(match.group(1).replace(',', ''))
            price_info["max_value"] = max_val
            price_info["midpoint"] = max_val // 2
            return price_info
        
        return price_info

    def identify_sections(self, text) -> Dict[str, str]:
        # step1: split texts into lines
        lines = text.split('\n')
        sections = {}
        current_section = None
        
        # step2: loop through each line and group by sections
        for line in lines:
            lower_line = line.lower().strip()
            
            # check if this line is a section header
            section_found = False
            for section_name, pattern in self.programs_sections.items():
                if re.search(pattern, lower_line, re.IGNORECASE):
                    # Start a new section
                    current_section = section_name
                    if current_section not in sections:
                        sections[current_section] = []
                    section_found = True
                    break
            
            # if it's not a header and we have a current section, add the line to it
            if not section_found and current_section is not None and line.strip():
                sections[current_section].append(line)
        
        # for sec in sections:
        #     print(f"Section: {sec}")
        # step3: join all lines for each section
        return {k: "\n".join(v).strip() for k, v in sections.items() if v}
    
    def split_section_into_tiers(self, section_name: str, section_text: str, tier_size: int = 1) -> List[Dict]:
        """
        Split a section text into tiers (chunks) with structured metadata including price ranges
        Each line typically represents one price tier
        
        Args:
            section_name: The program/section name (header)
            section_text: The content of the section
            tier_size: Number of lines per tier (default 1 - one line per tier)
        
        Returns:
            List of dictionaries with tier data and price metadata
        """
        lines = [line.strip() for line in section_text.split('\n') if line.strip()]
        tiers = []
        
        # Create tiers from the lines
        for i in range(0, len(lines), tier_size):
            tier_lines = lines[i:i + tier_size]
            tier_text = '\n'.join(tier_lines).strip()
            
            if tier_text:
                # Extract price range information
                price_info = self.extract_price_range(tier_text)
                
                tiers.append({
                    "header": section_name,
                    "tier": tier_text,
                    "price_info": price_info  # Structured price metadata
                })
        
        return tiers

    def split_text_chunks(self, text: str, project_id: int, asset_id: int, tier_size: int = 1):
        """
        Split text into program-based chunks (one chunk per program)
        Each program chunk contains full text and metadata with structured tier information
        
        Args:
            text: The full text content
            project_id: Project ID
            asset_id: Asset ID
            tier_size: Number of lines per tier (default 1 - each price tier is separate)
        
        Returns:
            List of DataChunk objects - one per program with tier metadata
        """
        # step1: split programs into sections 
        sections = self.identify_sections(text=text)
        
        if len(sections) == 0 or not sections:
            self.logger.info("number of chunks = 0")
            return []
        
        chunks = []
        chunk_order = 0
        
        for section_idx, (section_name, section_text) in enumerate(sections.items()):
            # step2: split each section into tiers with headers and price metadata
            programs_chunks = self.split_section_into_tiers(
                section_name=section_name,
                section_text=section_text,
                tier_size=tier_size
            )
            
            # step3: create ONE DataChunk per program with all tiers in metadata
            # Get fuel type from section mapping AND from content
            car_fuel = self.section_to_fuel.get(section_name)
            
            # If not found from section, try to extract from content
            if car_fuel is None:
                car_fuel = self.extract_car_fuel_type(section_text)
            
            # Build tier metadata array WITH IMPROVED PRICE EXTRACTION
            tiers_metadata = []
            for tier_data in programs_chunks:
                # Extract price info from both the tier text
                tier_text = tier_data["tier"]
                price_info = self.extract_price_range(tier_text)
                
                # If no price found, try to extract from the full tier data
                if price_info.get("min_value") is None and price_info.get("max_value") is None:
                    # Try alternate patterns or just use the extracted data
                    pass
                
                tier_info = {
                    "header": tier_data["header"],
                    "tier_text": tier_text,
                    "min_value": price_info.get("min_value"),
                    "max_value": price_info.get("max_value"),
                    "midpoint": price_info.get("midpoint")
                }
                tiers_metadata.append(tier_info)
            
            # Build structured metadata for the whole program
            # Extract min/max from all tiers for document-level filtering
            all_min_values = [t.get("min_value") for t in tiers_metadata if t.get("min_value") is not None]
            all_max_values = [t.get("max_value") for t in tiers_metadata if t.get("max_value") is not None]
            
            metadata = {
                "program": section_name,
                "car_fuel": car_fuel,
                "section_type": section_name,
                "tiers": tiers_metadata,  # Array of all tiers with their price ranges
                "min_price": min(all_min_values) if all_min_values else None,  # Document-level min
                "max_price": max(all_max_values) if all_max_values else None,  # Document-level max
            }
            
            chunk = DataChunk(
                chunk_section_type=section_name,
                chunk_text=section_text,  # Full program text
                chunk_metadata=metadata,  # Structured metadata with tiers array
                chunk_order=chunk_order,
                chunk_project_id=project_id,
                chunk_asset_id=asset_id,
                programs_chunks=programs_chunks  # Keep original tier data for reference
            )
            chunks.append(chunk)
            chunk_order += 1
        
        return chunks
        
            
            
            
                
                
        
        