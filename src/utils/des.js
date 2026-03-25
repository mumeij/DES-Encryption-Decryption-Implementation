// DES算法的前端实现
class DES {
  constructor(key) {
    if (key.length !== 8) {
      throw new Error('Key must be 8 bytes long');
    }
    this.key = key;
    this.subkeys = this.generateSubkeys();
  }

  // 初始置换表
  IP = [
    58, 50, 42, 34, 26, 18, 10, 2,
    60, 52, 44, 36, 28, 20, 12, 4,
    62, 54, 46, 38, 30, 22, 14, 6,
    64, 56, 48, 40, 32, 24, 16, 8,
    57, 49, 41, 33, 25, 17, 9, 1,
    59, 51, 43, 35, 27, 19, 11, 3,
    61, 53, 45, 37, 29, 21, 13, 5,
    63, 55, 47, 39, 31, 23, 15, 7
  ];

  // 逆初始置换表
  IP_INV = [
    40, 8, 48, 16, 56, 24, 64, 32,
    39, 7, 47, 15, 55, 23, 63, 31,
    38, 6, 46, 14, 54, 22, 62, 30,
    37, 5, 45, 13, 53, 21, 61, 29,
    36, 4, 44, 12, 52, 20, 60, 28,
    35, 3, 43, 11, 51, 19, 59, 27,
    34, 2, 42, 10, 50, 18, 58, 26,
    33, 1, 41, 9, 49, 17, 57, 25
  ];

  // 扩展置换表
  E = [
    32, 1, 2, 3, 4, 5,
    4, 5, 6, 7, 8, 9,
    8, 9, 10, 11, 12, 13,
    12, 13, 14, 15, 16, 17,
    16, 17, 18, 19, 20, 21,
    20, 21, 22, 23, 24, 25,
    24, 25, 26, 27, 28, 29,
    28, 29, 30, 31, 32, 1
  ];

  // S盒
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
  ];

  // P盒置换表
  P = [
    16, 7, 20, 21, 29, 12, 28, 17,
    1, 15, 23, 26, 5, 18, 31, 10,
    2, 8, 24, 14, 32, 27, 3, 9,
    19, 13, 30, 6, 22, 11, 4, 25
  ];

  // 密钥置换表PC-1
  PC1 = [
    57, 49, 41, 33, 25, 17, 9,
    1, 58, 50, 42, 34, 26, 18,
    10, 2, 59, 51, 43, 35, 27,
    19, 11, 3, 60, 52, 44, 36,
    63, 55, 47, 39, 31, 23, 15,
    7, 62, 54, 46, 38, 30, 22,
    14, 6, 61, 53, 45, 37, 29,
    21, 13, 5, 28, 20, 12, 4
  ];

  // 密钥置换表PC-2
  PC2 = [
    14, 17, 11, 24, 1, 5,
    3, 28, 15, 6, 21, 10,
    23, 19, 12, 4, 26, 8,
    16, 7, 27, 20, 13, 2,
    41, 52, 31, 37, 47, 55,
    30, 40, 51, 45, 33, 48,
    44, 49, 39, 56, 34, 53,
    46, 42, 50, 36, 29, 32
  ];

  // 循环左移位数
  static SHIFTS = [
    1, 1, 2, 2, 2, 2, 2, 2,
    1, 2, 2, 2, 2, 2, 2, 1
  ];

  // 生成子密钥
  generateSubkeys() {
    // 初始密钥置换PC-1
    const permutedKey = this.permute(this.stringToBytes(this.key), this.constructor.PC1, 56);
    
    // 分为左右两部分，各28位
    const C = permutedKey.slice(0, 4);
    const D = permutedKey.slice(4, 8);
    
    // 生成16个子密钥
    const subkeys = [];
    for (let i = 0; i < 16; i++) {
      // 循环左移
      const shiftedC = this.leftShift(C, this.constructor.SHIFTS[i]);
      const shiftedD = this.leftShift(D, this.constructor.SHIFTS[i]);
      
      // 合并C和D
      const CD = [...shiftedC, ...shiftedD];
      
      // 密钥置换PC-2
      subkeys.push(this.permute(CD, this.constructor.PC2, 48));
    }
    
    return subkeys;
  }

  // 字符串转字节数组
  stringToBytes(str) {
    const bytes = [];
    for (let i = 0; i < str.length; i++) {
      bytes.push(str.charCodeAt(i));
    }
    return bytes;
  }

  // 字节数组转字符串
  bytesToString(bytes) {
    let str = '';
    for (let i = 0; i < bytes.length; i++) {
      str += String.fromCharCode(bytes[i]);
    }
    return str;
  }

  // 置换函数
  permute(input, table, tableSize) {
    const output = new Array(Math.ceil(tableSize / 8)).fill(0);
    
    for (let i = 0; i < tableSize; i++) {
      const bitPos = table[i] - 1;
      const inputByte = Math.floor(bitPos / 8);
      const inputBit = 7 - (bitPos % 8);
      
      const outputByte = Math.floor(i / 8);
      const outputBit = 7 - (i % 8);
      
      if (inputByte < input.length) {
        const bit = (input[inputByte] >> inputBit) & 1;
        if (bit) {
          output[outputByte] |= (1 << outputBit);
        }
      }
    }
    
    return output;
  }

  // 循环左移
  leftShift(input, shifts) {
    if (shifts <= 0) {
      return [...input];
    }
    
    const output = [...input];
    
    for (let i = 0; i < shifts; i++) {
      const carry = (output[0] >> 7) & 1;
      for (let j = 0; j < output.length - 1; j++) {
        output[j] = (output[j] << 1) | ((output[j + 1] >> 7) & 1);
      }
      output[output.length - 1] = (output[output.length - 1] << 1) | carry;
    }
    
    return output;
  }

  // S盒替换
  sBox(input) {
    const output = new Array(4).fill(0);
    
    for (let i = 0; i < 8; i++) {
      const bytePos = Math.floor((i * 6) / 8);
      const bitPos = (i * 6) % 8;
      
      // 提取6位
      let b1 = (input[bytePos] >> (7 - bitPos)) & 1;
      let b2 = (input[bytePos] >> (6 - bitPos)) & 1;
      let b3 = (input[bytePos] >> (5 - bitPos)) & 1;
      let b4 = (input[bytePos] >> (4 - bitPos)) & 1;
      let b5 = (input[bytePos] >> (3 - bitPos)) & 1;
      let b6 = 0;
      
      if (bitPos > 2) {
        b6 = (input[bytePos + 1] >> (11 - bitPos)) & 1;
      } else {
        b6 = (input[bytePos] >> (2 - bitPos)) & 1;
      }
      
      // 计算行和列
      const row = (b1 << 1) | b6;
      const col = (b2 << 3) | (b3 << 2) | (b4 << 1) | b5;
      
      // 查找S盒
      const value = this.constructor.S[i][row][col];
      
      // 放入输出
      const outBytePos = Math.floor(i / 2);
      const outBitPos = (i % 2) * 4;
      output[outBytePos] |= (value << (4 - outBitPos));
    }
    
    return output;
  }

  // F函数
  fFunction(right, subkey) {
    // 扩展置换
    const expanded = this.permute(right, this.constructor.E, 48);
    
    // 异或
    const xored = this.xorVectors(expanded, subkey);
    
    // S盒替换
    const sBoxed = this.sBox(xored);
    
    // P盒置换
    const pBoxed = this.permute(sBoxed, this.constructor.P, 32);
    
    return pBoxed;
  }

  // 异或操作
  xorVectors(a, b) {
    const result = new Array(a.length).fill(0);
    for (let i = 0; i < a.length; i++) {
      if (i < b.length) {
        result[i] = a[i] ^ b[i];
      } else {
        result[i] = a[i];
      }
    }
    return result;
  }

  // 填充
  pad(input) {
    const padding = 8 - (input.length % 8);
    let padded = input;
    for (let i = 0; i < padding; i++) {
      padded += String.fromCharCode(padding);
    }
    return padded;
  }

  // 去填充
  unpad(input) {
    if (input.length === 0) {
      return input;
    }
    const padding = input.charCodeAt(input.length - 1);
    if (padding > 0 && padding <= 8) {
      return input.substring(0, input.length - padding);
    }
    return input;
  }

  // 加密
  encrypt(plaintext) {
    // 填充
    const padded = this.pad(plaintext);
    let ciphertext = '';
    
    // 分块加密
    for (let i = 0; i < padded.length; i += 8) {
      // 提取8字节块
      const block = this.stringToBytes(padded.substring(i, i + 8));
      
      // 初始置换
      const permuted = this.permute(block, this.constructor.IP, 64);
      
      // 分为左右两部分，各32位
      let L = permuted.slice(0, 4);
      let R = permuted.slice(4, 8);
      
      // 16轮迭代
      for (let j = 0; j < 16; j++) {
        const temp = [...R];
        R = this.xorVectors(L, this.fFunction(R, this.subkeys[j]));
        L = temp;
      }
      
      // 交换左右部分
      const combined = [...R, ...L];
      
      // 逆初始置换
      const final = this.permute(combined, this.constructor.IP_INV, 64);
      
      // 添加到密文
      ciphertext += this.bytesToString(final);
    }
    
    return ciphertext;
  }

  // 解密
  decrypt(ciphertext) {
    let plaintext = '';
    
    // 分块解密
    for (let i = 0; i < ciphertext.length; i += 8) {
      // 提取8字节块
      const block = this.stringToBytes(ciphertext.substring(i, i + 8));
      
      // 初始置换
      const permuted = this.permute(block, this.constructor.IP, 64);
      
      // 分为左右两部分，各32位
      let L = permuted.slice(0, 4);
      let R = permuted.slice(4, 8);
      
      // 16轮迭代（使用子密钥的逆序）
      for (let j = 15; j >= 0; j--) {
        const temp = [...R];
        R = this.xorVectors(L, this.fFunction(R, this.subkeys[j]));
        L = temp;
      }
      
      // 交换左右部分
      const combined = [...R, ...L];
      
      // 逆初始置换
      const final = this.permute(combined, this.constructor.IP_INV, 64);
      
      // 添加到明文
      plaintext += this.bytesToString(final);
    }
    
    // 去填充
    return this.unpad(plaintext);
  }
}

export default DES;