from PIL import Image

# Custom LSB steganography with odd-then-even-reversed pixel order

def _custom_pixel_order_gen(width, height):
    total = width * height
    # Odd indices in order
    for i in range(1, total, 2):
        yield i
    # Even indices in reverse order
    for i in range(total - 2 if total % 2 == 0 else total - 1, -1, -2):
        yield i

def _int_to_bin_list(data):
    return (int(b) for b in data)

def custom_lsb_hide(cover_image_path, message, output_path):
    try:
        img = Image.open(cover_image_path)
        if img.mode != 'RGB':
            img = img.convert('RGB')
        width, height = img.size
        pixels = list(img.getdata())
    except Exception as e:
        raise ValueError(f'Failed to open or process cover image: {e}')

    # Convert message to bits
    try:
        message_bytes = message.encode('utf-8')
        message_len = len(message_bytes)
        message_len_bits = f'{message_len:032b}'  # 32 bits for length
        message_bits = list(_int_to_bin_list(message_len_bits))
        message_bits.extend(_int_to_bin_list(''.join(f'{byte:08b}' for byte in message_bytes)))
    except Exception as e:
        raise ValueError(f'Failed to encode message: {e}')

    total_bits = len(message_bits)
    if total_bits > len(pixels) * 3:
        raise ValueError('Message too large to hide in image.')
    if total_bits == 32:
        raise ValueError('Message is empty.')

    # Work directly on a copy of the pixel list
    flat_pixels = [list(p) for p in pixels]
    bit_iter = iter(message_bits)
    done = False
    for idx in _custom_pixel_order_gen(width, height):
        px = flat_pixels[idx]
        for c in range(3):
            try:
                bit = next(bit_iter)
            except StopIteration:
                done = True
                break
            px[c] = (px[c] & ~1) | bit
        flat_pixels[idx] = px
        if done:
            break

    try:
        new_img = Image.new('RGB', (width, height))
        new_img.putdata([tuple(p) for p in flat_pixels])
        new_img.save(output_path)
    except Exception as e:
        raise ValueError(f'Failed to save stego image: {e}')


def custom_lsb_reveal(stego_image_path):
    try:
        img = Image.open(stego_image_path)
        if img.mode != 'RGB':
            img = img.convert('RGB')
        width, height = img.size
        pixels = list(img.getdata())
    except Exception as e:
        raise ValueError(f'Failed to open or process stego image: {e}')

    bits = []
    total_bits = None
    for idx in _custom_pixel_order_gen(width, height):
        px = pixels[idx]
        for c in range(3):
            bits.append(px[c] & 1)
            if len(bits) == 32 and total_bits is None:
                try:
                    message_len = int(''.join(str(b) for b in bits[:32]), 2)
                    total_bits = 32 + message_len * 8
                except Exception:
                    raise ValueError('No valid hidden message found (invalid length header).')
            if total_bits is not None and len(bits) >= total_bits:
                break
        if total_bits is not None and len(bits) >= total_bits:
            break
    if len(bits) < 32:
        raise ValueError('No hidden message found (not enough data).')
    message_len = int(''.join(str(b) for b in bits[:32]), 2)
    if message_len == 0:
        raise ValueError('No hidden message found (length is zero).')
    message_bits = bits[32:32+message_len*8]
    if len(message_bits) < message_len*8:
        raise ValueError('Incomplete hidden message data.')
    message_bytes = bytearray()
    for i in range(0, len(message_bits), 8):
        byte = 0
        for b in message_bits[i:i+8]:
            byte = (byte << 1) | b
        message_bytes.append(byte)
    try:
        return message_bytes.decode('utf-8')
    except Exception as e:
        raise ValueError(f'Failed to decode hidden message: {e}')