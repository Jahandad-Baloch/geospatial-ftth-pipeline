#!/bin/bash

# Ensure output directory exists
mkdir -p data/outputs

# Function to convert PDF to DXF
convert_pdf() {
  local pdf_path="$1"
  local filename=$(basename "$pdf_path")
  local base_name="${filename%.*}"
  
  # Get total page count using pdfinfo (poppler-utils)
  if command -v pdfinfo >/dev/null 2>&1; then
    pages=$(pdfinfo "$pdf_path" | grep -i "^Pages:" | awk '{print $2}')
  else
    # Fallback to 1 if pdfinfo is not installed
    pages=1
  fi

  echo "=================================================="
  echo "Processing: $filename ($pages page(s))"
  echo "=================================================="

  if [ "$pages" -gt 1 ]; then
    # Multi-page PDF: Export each page as an individual DXF
    for (( page=1; page<=pages; page++ )); do
      out_dxf="data/outputs/${base_name}-page-${page}.dxf"
      echo "  --> Exporting Page $page/$pages to $out_dxf"
      inkscape --pdf-poppler \
        --pages=$page \
        --export-type="dxf" \
        --export-filename="$out_dxf" \
        "$pdf_path"
    done
  else
    # Single-page PDF: Direct 1-to-1 conversion
    out_dxf="data/outputs/${base_name}.dxf"
    echo "  --> Exporting single page to $out_dxf"
    inkscape --pdf-poppler \
      --export-type="dxf" \
      --export-filename="$out_dxf" \
      "$pdf_path"
  fi
}

# Process each file
convert_pdf "data/vector-pdfs/Concept_Draft_Plan.PDF"
convert_pdf "data/vector-pdfs/Draft_Plan_of_Subdivision.PDF"
convert_pdf "data/vector-pdfs/Conceptual_Civil_Plan_Set.PDF"
convert_pdf "data/vector-pdfs/Preliminary_Streetscape_Plans.PDF"

echo "=================================================="
echo "All conversions complete! Outputs saved in data/outputs/"