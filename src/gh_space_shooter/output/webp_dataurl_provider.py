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
        super().__init__(output_path)

    def encode(self, frames: Iterator[Image.Image], frame_duration: int) -> bytes:
        """
        Encode frames as a WebP data URL.

        Args:
            frames: Iterator of PIL Images
            frame_duration: Duration of each frame in milliseconds

        Returns:
            The data URL string as bytes (for consistency with other providers)
        """
        frame_list = list(frames)

        if not frame_list:
            data_url = ""
        else:
            # Encode as WebP using same settings as WebPOutputProvider
            buffer = BytesIO()
            frame_list[0].save(
                buffer,
                format="webp",
                save_all=True,
                append_images=frame_list[1:],
                duration=frame_duration,
                loop=0,
                lossless=True,
                quality=100,
                method=4,
            )

            # Convert to data URL
            webp_bytes = buffer.getvalue()
            base64_data = base64.b64encode(webp_bytes).decode("ascii")
            data_url = f"data:image/webp;base64,{base64_data}"

        # Return data URL as bytes
        return data_url.encode("utf-8")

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
        # Decode the data URL from bytes to string
        data_url = data.decode("utf-8")
    
        # Create the HTML img tag
        img_tag = f'<img src="{data_url}" />'
    
        # Create the full content with section markers
        content = f"{_SECTION_START_MARKER}\n{img_tag}\n{_SECTION_END_MARKER}"
    
        # Check if file exists
        if os.path.exists(self.output_path):
            # Read existing content
            with open(self.output_path, 'r', encoding='utf-8') as f:
                existing_content = f.read()
        
            # Validate and replace content between markers
            start_idx = existing_content.find(_SECTION_START_MARKER)
            end_idx = existing_content.find(_SECTION_END_MARKER)
        
            if start_idx == -1 or end_idx == -1:
                raise ValueError("Section markers missing or in wrong order")
        
            if start_idx >= end_idx:
                raise ValueError("Section markers in wrong order")
        
            # Replace content between markers
            new_content = (
                existing_content[:start_idx] + 
                content + 
                existing_content[end_idx + len(_SECTION_END_MARKER):]
            )
        else:
            # New file - just write the content with markers
            new_content = content
    
        # Write to file
        with open(self.output_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
