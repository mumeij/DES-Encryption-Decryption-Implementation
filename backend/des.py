import base64
from http.server import HTTPServer, BaseHTTPRequestHandler
import json

class DES:
    def __init__(self, key):
        if len(key) != 8:
            raise ValueError("Key must be 8 bytes long")
        self.key = key
        self.subkeys = self.generate_subkeys()

    # 初始置换表
    IP = [
        58, 50, 42, 34, 26, 18, 10, 2,
        60, 52, 44, 36, 28, 20, 12, 4,
        62, 54, 46, 38, 30, 22, 14, 6,
        64, 56, 48, 40, 32, 24, 16, 8,
        57, 49, 41, 33, 25, 17, 9, 1,
        59, 51, 43, 35, 27, 19, 11, 3,
        61, 53, 45, 37, 29, 21, 13, 5,
        63, 55, 47, 39, 31, 23, 15, 7
    ]

    # 逆初始置换表
    IP_INV = [
        40, 8, 48, 16, 56, 24, 64, 32,
        39, 7, 47, 15, 55, 23, 63, 31,
        38, 6, 46, 14, 54, 22, 62, 30,
        37, 5, 45, 13, 53, 21, 61, 29,
        36, 4, 44, 12, 52, 20, 60, 28,
        35, 3, 43, 11, 51, 19, 59, 27,
        34, 2, 42, 10, 50, 18, 58, 26,
        33, 1, 41, 9, 49, 17, 57, 25
    ]

    # 扩展置换表
    E = [
        32, 1, 2, 3, 4, 5,
        4, 5, 6, 7, 8, 9,
        8, 9, 10, 11, 12, 13,
        12, 13, 14, 15, 16, 17,
        16, 17, 18, 19, 20, 21,
        20, 21, 22, 23, 24, 25,
        24, 25, 26, 27, 28, 29,
        28, 29, 30, 31, 32, 1
    ]

    # S盒
    S = [
        [
            [14, 4, 13, 1, 2, 15, 11, 8, 3, 10, 6, 12, 5, 9, 0, 7],
            [0, 15, 7, 4, 14, 2, 13, 1, 10, 6, 12, 11, 9, 5, 3, 8],
            [4, 1, 14, 8, 13, 6, 2, 11, 15, 12, 9, 7, 3, 10, 5, 0],
            [15, 12, 8, 2, 4, 9, 1, 7, 5, 11, 3, 14, 10, 0, 6, 13]
        ],
        [
            [15, 1, 8, 14, 6, 11, 3, 4, 9, 7, 2, 13, 12, 0, 5, 10],
            [3, 13, 4, 7, 15, 2, 8, 14, 12, 0, 1, 10, 6, 9, 11, 5],
            [0, 14, 7, 11, 10, 4, 13, 1, 5, 8, 12, 6, 9, 3, 2, 15],
            [13, 8, 10, 1, 3, 15, 4, 2, 11, 6, 7, 12, 0, 5, 14, 9]
        ],
        [
            [10, 0, 9, 14, 6, 3, 15, 5, 1, 13, 12, 7, 11, 4, 2, 8],
            [13, 7, 0, 9, 3, 4, 6, 10, 2, 8, 5, 14, 12, 11, 15, 1],
            [13, 6, 4, 9, 8, 15, 3, 0, 11, 1, 2, 12, 5, 10, 14, 7],
            [1, 10, 13, 0, 6, 9, 8, 7, 4, 15, 14, 3, 11, 5, 2, 12]
        ],
        [
            [7, 13, 14, 3, 0, 6, 9, 10, 1, 2, 8, 5, 11, 12, 4, 15],
            [13, 8, 11, 5, 6, 15, 0, 3, 4, 7, 2, 12, 1, 10, 14, 9],
            [10, 6, 9, 0, 12, 11, 7, 13, 15, 1, 3, 14, 5, 2, 8, 4],
            [3, 15, 0, 6, 10, 1, 13, 8, 9, 4, 5, 11, 12, 7, 2, 14]
        ],
        [
            [2, 12, 4, 1, 7, 10, 11, 6, 8, 5, 3, 15, 13, 0, 14, 9],
            [14, 11, 2, 12, 4, 7, 13, 1, 5, 0, 15, 10, 3, 9, 8, 6],
            [4, 2, 1, 11, 10, 13, 7, 8, 15, 9, 12, 5, 6, 3, 0, 14],
            [11, 8, 12, 7, 1, 14, 2, 13, 6, 15, 0, 9, 10, 4, 5, 3]
        ],
        [
            [12, 1, 10, 15, 9, 2, 6, 8, 0, 13, 3, 4, 14, 7, 5, 11],
            [10, 15, 4, 2, 7, 12, 9, 5, 6, 1, 13, 14, 0, 11, 3, 8],
            [9, 14, 15, 5, 2, 8, 12, 3, 7, 0, 4, 10, 1, 13, 11, 6],
            [4, 3, 2, 12, 9, 5, 15, 10, 11, 14, 1, 7, 6, 0, 8, 13]
        ],
        [
            [4, 11, 2, 14, 15, 0, 8, 13, 3, 12, 9, 7, 5, 10, 6, 1],
            [13, 0, 11, 7, 4, 9, 1, 10, 14, 3, 5, 12, 2, 15, 8, 6],
            [1, 4, 11, 13, 12, 3, 7, 14, 10, 15, 6, 8, 0, 5, 9, 2],
            [6, 11, 13, 8, 1, 4, 10, 7, 9, 5, 0, 15, 14, 2, 3, 12]
        ],
        [
            [13, 2, 8, 4, 6, 15, 11, 1, 10, 9, 3, 14, 5, 0, 12, 7],
            [1, 15, 13, 8, 10, 3, 7, 4, 12, 5, 6, 11, 0, 14, 9, 2],
            [7, 11, 4, 1, 9, 12, 14, 2, 0, 6, 10, 13, 15, 3, 5, 8],
            [2, 1, 14, 7, 4, 10, 8, 13, 15, 12, 9, 0, 3, 5, 6, 11]
        ]
    ]

    # P盒置换表
    P = [
        16, 7, 20, 21, 29, 12, 28, 17,
        1, 15, 23, 26, 5, 18, 31, 10,
        2, 8, 24, 14, 32, 27, 3, 9,
        19, 13, 30, 6, 22, 11, 4, 25
    ]

    # 密钥置换表PC-1
    PC1 = [
        57, 49, 41, 33, 25, 17, 9,
        1, 58, 50, 42, 34, 26, 18,
        10, 2, 59, 51, 43, 35, 27,
        19, 11, 3, 60, 52, 44, 36,
        63, 55, 47, 39, 31, 23, 15,
        7, 62, 54, 46, 38, 30, 22,
        14, 6, 61, 53, 45, 37, 29,
        21, 13, 5, 28, 20, 12, 4
    ]

    # 密钥置换表PC-2
    PC2 = [
        14, 17, 11, 24, 1, 5,
        3, 28, 15, 6, 21, 10,
        23, 19, 12, 4, 26, 8,
        16, 7, 27, 20, 13, 2,
        41, 52, 31, 37, 47, 55,
        30, 40, 51, 45, 33, 48,
        44, 49, 39, 56, 34, 53,
        46, 42, 50, 36, 29, 32
    ]

    # 循环左移位数
    SHIFTS = [
        1, 1, 2, 2, 2, 2, 2, 2,
        1, 2, 2, 2, 2, 2, 2, 1
    ]

    def generate_subkeys(self):
        # 初始密钥置换PC-1
        permuted_key = self.permute(self.string_to_bytes(self.key), self.PC1, 56)
        
        # 分为左右两部分，各28位
        C = permuted_key[:4]
        D = permuted_key[4:8]
        
        # 生成16个子密钥
        subkeys = []
        for i in range(16):
            # 循环左移
            shifted_C = self.left_shift(C, self.SHIFTS[i])
            shifted_D = self.left_shift(D, self.SHIFTS[i])
            
            # 合并C和D
            CD = shifted_C + shifted_D
            
            # 密钥置换PC-2
            subkeys.append(self.permute(CD, self.PC2, 48))
        
        return subkeys

    def string_to_bytes(self, s):
        return list(s.encode('utf-8'))

    def bytes_to_string(self, b):
        return bytes([c & 0xFF for c in b]).decode('utf-8', errors='ignore')

    def permute(self, input_bytes, table, table_size):
        output = [0] * ((table_size + 7) // 8)
        
        for i in range(table_size):
            bit_pos = table[i] - 1
            input_byte = bit_pos // 8
            input_bit = 7 - (bit_pos % 8)
            
            output_byte = i // 8
            output_bit = 7 - (i % 8)
            
            if input_byte < len(input_bytes):
                bit = (input_bytes[input_byte] >> input_bit) & 1
                if bit:
                    output[output_byte] |= (1 << output_bit)
        
        return output

    def left_shift(self, input_bytes, shifts):
        if shifts <= 0:
            return input_bytes.copy()
            
        output = input_bytes.copy()
        
        for _ in range(shifts):
            carry = (output[0] >> 7) & 1
            for i in range(len(output) - 1):
                output[i] = (output[i] << 1) | ((output[i + 1] >> 7) & 1)
            output[-1] = (output[-1] << 1) | carry
        
        return output

    def s_box(self, input_bytes):
        output = [0] * 4
        bits = []  # 用于存储48位的列表

        # 第一步：将6字节的input_bytes转换为48位的位列表
        for byte in input_bytes:
            for bit_index in range(7, -1, -1):  # 从最高位开始
                bits.append((byte >> bit_index) & 1)
        # 此时bits应是一个长度为48的列表

        # 第二步：处理8个6位组
        for i in range(8):
            start = i * 6
            # 提取6位
            b = bits[start:start+6]
            # 计算行和列
            row = (b[0] << 1) | b[5]
            col = (b[1] << 3) | (b[2] << 2) | (b[3] << 1) | b[4]
            # 查找S盒
            value = self.S[i][row][col]
            # 将4位输出放入output的适当位置
            output_byte_index = i // 2
            bit_offset = (1 - (i % 2)) * 4  # 第一个组放高4位，第二个组放低4位
            output[output_byte_index] |= (value << (4 - bit_offset))
        
        return output

    def f_function(self, right, subkey):
        # 扩展置换
        expanded = self.permute(right, self.E, 48)
        
        # 异或
        xored = self.xor_vectors(expanded, subkey)
        
        # S盒替换
        s_boxed = self.s_box(xored)
        
        # P盒置换
        p_boxed = self.permute(s_boxed, self.P, 32)
        
        return p_boxed

    def xor_vectors(self, a, b):
        result = [0] * len(a)
        for i in range(len(a)):
            if i < len(b):
                result[i] = a[i] ^ b[i]
            else:
                result[i] = a[i]
        return result

    def pad(self, input_str):
        padding = 8 - (len(input_str) % 8)
        padded = input_str
        for _ in range(padding):
            padded += chr(padding)
        return padded

    def unpad(self, input_str):
        if not input_str:
            return input_str
        padding = ord(input_str[-1])
        if 0 < padding <= 8:
            return input_str[:-padding]
        return input_str

    def encrypt(self, plaintext):
        # 将UTF-8字符串转换为字节数组
        plaintext_bytes = list(plaintext.encode('utf-8'))
        ciphertext = ""
        
        # 分块加密
        for i in range(0, len(plaintext_bytes), 8):
            # 提取8字节块
            block = plaintext_bytes[i:i+8]
            # 补齐到8字节
            while len(block) < 8:
                block.append(0)
            
            # 初始置换
            permuted = self.permute(block, self.IP, 64)
            
            # 分为左右两部分，各32位
            L = permuted[:4]
            R = permuted[4:8]
            
            # 16轮迭代
            for j in range(16):
                temp = R.copy()
                R = self.xor_vectors(L, self.f_function(R, self.subkeys[j]))
                L = temp
            
            # 交换左右部分
            combined = R + L
            
            # 逆初始置换
            final = self.permute(combined, self.IP_INV, 64)
            
            # 添加到密文
            ciphertext += ''.join([chr(c & 0xFF) for c in final])
        
        return ciphertext

    def decrypt(self, ciphertext):
        # 分块解密
        decrypted_bytes = []
        for i in range(0, len(ciphertext), 8):
            # 提取8字节块
            block = [ord(c) for c in ciphertext[i:i+8]]
            # 补齐到8字节
            while len(block) < 8:
                block.append(0)
            
            # 初始置换
            permuted = self.permute(block, self.IP, 64)
            
            # 分为左右两部分，各32位
            L = permuted[:4]
            R = permuted[4:8]
            
            # 16轮迭代（使用子密钥的逆序）
            for j in range(15, -1, -1):
                temp = R.copy()
                R = self.xor_vectors(L, self.f_function(R, self.subkeys[j]))
                L = temp
            
            # 交换左右部分
            combined = R + L
            
            # 逆初始置换
            final = self.permute(combined, self.IP_INV, 64)
            
            # 添加到解密后的字节数组
            decrypted_bytes.extend([c & 0xFF for c in final])
        
        # 移除末尾的填充字节
        while decrypted_bytes and decrypted_bytes[-1] == 0:
            decrypted_bytes.pop()
        
        # 将字节数组转换为UTF-8字符串
        try:
            plaintext = bytes(decrypted_bytes).decode('utf-8')
        except UnicodeDecodeError:
            plaintext = bytes(decrypted_bytes).decode('utf-8', errors='ignore')
        
        return plaintext

class DESHTTPHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/encrypt':
            self.handle_encrypt()
        elif self.path == '/decrypt':
            self.handle_decrypt()
        else:
            self.send_error(404, "Not Found")

    def handle_encrypt(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        data = json.loads(post_data)
        
        print('接收到加密请求:', data)
        
        try:
            key = data['key']
            text = data['text']
            
            print('密钥:', key)
            print('明文:', text)
            
            if len(key) != 8:
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({"error": "Key must be 8 bytes long"}).encode('utf-8'))
                return
            
            des = DES(key)
            encrypted = des.encrypt(text)
            encoded = base64.b64encode(encrypted.encode('latin-1')).decode('utf-8')
            print('加密结果:', encoded)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({"data": encoded}).encode('utf-8'))
        except Exception as e:
            print('加密错误:', str(e))
            self.send_response(400)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))

    def handle_decrypt(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        data = json.loads(post_data)
        
        try:
            key = data['key']
            text = data['text']
            
            if len(key) != 8:
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({"error": "Key must be 8 bytes long"}).encode('utf-8'))
                return
            
            des = DES(key)
            # 解码Base64
            decoded = base64.b64decode(text).decode('latin-1')
            decrypted = des.decrypt(decoded)
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({"data": decrypted}).encode('utf-8'))
        except Exception as e:
            self.send_response(400)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode('utf-8'))

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

if __name__ == '__main__':
    server_address = ('', 8081)
    httpd = HTTPServer(server_address, DESHTTPHandler)
    print('Server running on port 8081...')
    httpd.serve_forever()
