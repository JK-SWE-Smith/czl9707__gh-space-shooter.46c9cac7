"""WebP data URL output provider."""

import base64
import os
from io import BytesIO
from typing import Iterator
from PIL import Image
from .base import OutputProvider


# Section markers for injection mode
_SECTION_START_MARKER = "<!--START_SECTION:space-shooter-->"
_SECTION_END_MARKER = "<!--END_SECTION:space-shooter-->"


class WebpDataUrlOutputProvider(OutputProvider):
    """Output provider that generates WebP as a data URL and writes an HTML img tag to a file."""

    def __init__(self, output_path: str):
        """
        Initialize the provider with an output file path.

        Args:
            output_path: Path to the text file where the HTML img tag will be written
        """
        self.output_path = output_path

    def encode(self, frames: Iterator[Image.Image], frame_duration: int
        ) -> bytes:
        """
        Encode frames as a WebP data URL.

        Args:
            frames: Iterator of PIL Images
            frame_duration: Duration of each frame in milliseconds

        Returns:
            The data URL string as bytes (for consistency with other providers)
        """
        # Convert iterator to list to allow multiple uses
        frames_list = list(frames)
        
        if not frames_list:
            raise ValueError("No frames provided")
        
        # Create a BytesIO buffer to hold the WebP data
        buffer = BytesIO()
        
        # Save as animated WebP
        first_frame = frames_list[0]
        if len(frames_list) > 1:
            # For animated WebP
            first_frame.save(
                buffer,
                format='WEBP',
                save_all=True,
                append_images=frames_list[1:],
                duration=frame_duration,
                loop=0
            )
        else:
            # Single frame
            first_frame.save(buffer, format='WEBP')
        
        # Get the WebP bytes
        webp_data = buffer.getvalue()
        
        # Encode as base64
        base64_data = base64.b64encode(webp_data).decode('ascii')
        
        # Create data URL
        data_url = f"data:image/webp;base64,{base64_data}"
        
        return data_url.encode('utf-8')

    def write(self, data: bytes) -> None:
        """
        Write data URL to file as an HTML img tag with section-based injection.

        For new files, wraps content in section markers.
        For existing files, validates and replaces content between markers.

        Args:
            data: Data URL as bytes (will be decoded as UTF-8 text)

        Raises:
            ValueError: If section markers are missing or in wrong order
        """
        # Decode the data URL from bytes
        data_url = data.decode('utf-8')
        
        # Create HTML img tag
        html_content = f'<img src="{data_url}" alt="Animated WebP" />'
        
        # Check if file exists
        if os.path.exists(self.output_path):
            # Read existing content
            with open(self.output_path, 'r', encoding='utf-8') as f:
                existing_content = f.read()
            
            # Validate markers exist
            if _SECTION_START_MARKER not in existing_content:
                raise ValueError("Missing START_SECTION marker in existing file")
            
            if _SECTION_END_MARKER not in existing_content:
                raise ValueError("Missing END_SECTION marker in existing file")
            
            # Check order of markers
            start_idx = existing_content.find(_SECTION_START_MARKER)
            end_idx = existing_content.find(_SECTION_END_MARKER)
            
            if start_idx > end_idx:
                raise ValueError("Section markers in wrong order")
            
            # Replace content between markers
            before = existing_content[:start_idx + len(_SECTION_START_MARKER)]
            after = existing_content[end_idx:]
            new_content = before + "\n" + html_content + "\n" + after
        else:
            # New file - wrap content in section markers
            new_content = _SECTION_START_MARKER + "\n" + html_content + "\n" + _SECTION_END_MARKER
        
        # Write to file
        with open(self.output_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
