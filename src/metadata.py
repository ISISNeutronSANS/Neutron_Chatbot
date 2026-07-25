import re
from pathlib import Path

def extract_metadata(file_path: Path, content: str):
    """
    Extracts metadata from a markdown file.
    Tries to find YAML frontmatter, markdown headers, and bold key-value pairs.
    """
    metadata = {
        "source": str(file_path),
        "instrument": "Unknown",
        "facility": "Unknown",
        "technique": "Unknown",
        "author": "Unknown",
        "title": file_path.stem,
        "date": "Unknown",
        "doi": "Unknown",
        "url": "Unknown",
        "id": "Unknown",
        "links": "Unknown",
        "oai_id": "Unknown"
    }

    # 1. Try to extract YAML frontmatter (--- key: value ---)
    yaml_match = re.match(r'^---\s*(.*?)\s*---', content, re.DOTALL)
    if yaml_match:
        yaml_content = yaml_match.group(1)
        for line in yaml_content.split('\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip().lower()
                value = value.strip()
                if key in metadata:
                    metadata[key] = value

    # 2. Try to extract title from the first H1 header (# Title)
    if metadata["title"] == file_path.stem:
        title_match = re.search(r'^#\s+(.*)$', content, re.MULTILINE)
        if title_match:
            metadata["title"] = title_match.group(1).strip()

    # 3. Try to extract bold key-value pairs (e.g., **DOI:** 10.xxx)
    # Pattern: **Key:** Value
    kv_pairs = re.findall(r'^\s*\*\*(.*?):\*\*\s*(.*)$', content, re.MULTILINE)
    for key, value in kv_pairs:
        key = key.strip().lower()
        value = value.strip()
        # Map common variants to metadata keys
        mapping = {
            "id": "id",
            "doi": "doi",
            "year": "date",
            "source fulltext urls": "url",
            "links": "links",
            "oai id": "oai_id",
            "publisher": "facility" # Simple fallback
        }
        if key in mapping:
            metadata[mapping[key]] = value
        elif key in metadata:
            metadata[key] = value

    # 4. Try to extract from specific sections (## Section Name)
    section_matches = list(re.finditer(r'^##\s+(.*)$', content, re.MULTILINE))
    for j in range(len(section_matches)):
        start = section_matches[j].end()
        end = section_matches[j+1].start() if j + 1 < len(section_matches) else len(content)
        section_content = content[start:end].strip()
        header = section_matches[j].group(1).strip().lower()

        if header == "source fulltext urls" and metadata["url"] == "Unknown":
            lines = [l.strip() for l in section_content.split('\n') if l.strip()]
            if lines:
                metadata["url"] = lines[0]
        elif header == "oai ids" and metadata["oai_id"] == "Unknown":
            lines = [l.strip() for l in section_content.split('\n') if l.strip()]
            if lines:
                metadata["oai_id"] = lines[0]
        elif header == "links" and metadata["links"] == "Unknown":
            # Look for first URL in the section
            url_match = re.search(r'https?://\S+', section_content)
            if url_match:
                metadata["links"] = url_match.group(0)
        elif header == "authors" and metadata["author"] == "Unknown":
            lines = [l.strip() for l in section_content.split('\n') if l.strip()]
            if lines:
                metadata["author"] = lines[0]

    # Fallback: extract facility from path if unknown
    path_parts = file_path.parts
    for part in path_parts:
        if part.lower() == "isis":
            metadata["facility"] = "ISIS"
        elif part.lower() == "ill":
            metadata["facility"] = "ILL"
        elif part.lower() == "ess":
            metadata["facility"] = "ESS"

    return metadata

def extract_abstract(content: str):
    """
    Extracts the abstract section from a markdown file.
    The abstract is expected to be under a '## Abstract' header.
    """
    pattern = r'^##\s+Abstract\s*\n(.*?)(?=\n##\s+|$)'
    match = re.search(pattern, content, re.DOTALL | re.MULTILINE | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return ""
