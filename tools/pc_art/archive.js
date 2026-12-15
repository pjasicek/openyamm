// PNGs are already compressed. Store them unchanged in a small, single-disk ZIP.
async function artArchive(files) {
  const local = [], central = [];
  let offset = 0, directorySize = 0;
  const table = Uint32Array.from({length: 256}, (_, n) => {
    for (let k = 0; k < 8; k++) n = (n >>> 1) ^ (n & 1 ? 0xedb88320 : 0);
    return n;
  });
  for (const [name, blob] of Object.entries(files)) {
    const path = new TextEncoder().encode(name);
    const bytes = new Uint8Array(await blob.arrayBuffer());
    let crc = -1;
    for (const b of bytes) crc = table[(crc ^ b) & 255] ^ (crc >>> 8);
    const record = new DataView(new ArrayBuffer(46));
    record.setUint32(0, 0x02014b50, true);
    record.setUint16(4, 20, true);
    record.setUint16(6, 20, true);
    record.setUint16(14, 33, true); // 1980-01-01
    record.setUint32(16, ~crc, true);
    record.setUint32(20, bytes.length, true);
    record.setUint32(24, bytes.length, true);
    record.setUint16(28, path.length, true);
    record.setUint32(42, offset, true);
    local.push(new Uint8Array([80, 75, 3, 4]), record.buffer.slice(6, 32), path, bytes);
    central.push(record, path);
    offset += 30 + path.length + bytes.length;
    directorySize += 46 + path.length;
  }
  const end = new DataView(new ArrayBuffer(22));
  end.setUint32(0, 0x06054b50, true);
  end.setUint16(8, central.length / 2, true);
  end.setUint16(10, central.length / 2, true);
  end.setUint32(12, directorySize, true);
  end.setUint32(16, offset, true);
  return new Blob([...local, ...central, end], {type: "application/zip"});
}
