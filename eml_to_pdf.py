import email
import os
from email.parser import Parser

def download_pdf_from_eml(eml_filepath, output_directory="."):
    """
    Downloads PDF attachments from a single EML file.
    """
    downloaded_pdfs = []

    try:
        with open(eml_filepath, 'r', encoding='utf-8') as eml_file:
            msg = Parser().parse(eml_file)
    except UnicodeDecodeError:
        try:
            with open(eml_filepath, 'r', encoding='latin-1') as eml_file: # Try latin-1 encoding
                msg = Parser().parse(eml_file)
        except Exception as e:
            print(f"Error reading EML file (even with latin-1): {e}")
            return []
    except FileNotFoundError:
        print(f"Error: File not found at {eml_filepath}")
        return []
    except PermissionError as e:
        print(f"Error: Permission denied when opening EML file: {e}")
        return []
    except Exception as e:
        print(f"Error parsing EML file: {e}")
        return []

    if not os.path.exists(output_directory):
        try:
            os.makedirs(output_directory)
        except PermissionError as e:
            print(f"Error: Permission denied when creating directory {output_directory}: {e}")
            return []
        except Exception as e:
            print(f"Error creating directory: {e}")
            return []

    for part in msg.walk():
        if part.get_content_maintype() == 'multipart':
            continue
        if part.get('Content-Disposition') is None:
            continue

        filename = part.get_filename()
        if filename and filename.lower().endswith('.pdf'):

            # Remove the directory part of the filename
            filename = os.path.basename(filename) #Extract just the filename
            filepath = os.path.join(output_directory, filename)

            try:
                with open(filepath, 'wb') as f:
                    f.write(part.get_payload(decode=True))
                downloaded_pdfs.append(filename)
                print(f"Downloaded PDF: {filename} to {output_directory}")
            except PermissionError as e:
                print(f"Error: Permission denied when writing PDF to {filepath}: {e}")
            except Exception as e:
                print(f"Error saving PDF {filename}: {e}")

    return downloaded_pdfs

def process_eml_directory(eml_directory, output_directory):
    """
    Processes all EML files in a directory and downloads their PDF attachments.

    Args:
        eml_directory (str): The directory containing the EML files.
        output_directory (str): The directory to save the PDF attachments.
    """

    if not os.path.isdir(eml_directory):
        print(f"Error: {eml_directory} is not a valid directory.")
        return

    for filename in os.listdir(eml_directory):
        if filename.endswith(".eml"):  # Only process EML files
            eml_filepath = os.path.join(eml_directory, filename)
            print(f"Processing EML file: {eml_filepath}")  # Indicate which file is being processed
            downloaded_files = download_pdf_from_eml(eml_filepath, output_directory)

            if downloaded_files:
                print(f"  Successfully downloaded the following PDFs from {filename}:")
                for pdf_filename in downloaded_files:
                    print(f"  - {pdf_filename}")
            else:
                print(f"  No PDF attachments found or an error occurred in {filename}.")

# Example usage:
if __name__ == '__main__':
    eml_directory = 'D:/Scrap/zomato/eml/'  # Replace with the directory containing your EML files
    output_dir = 'D:/Scrap/zomato/pdf/'  # Replace with the desired output directory

    process_eml_directory(eml_directory, output_dir)

    print("Processing complete.")