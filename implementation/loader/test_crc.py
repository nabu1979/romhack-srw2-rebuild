"""Execute emitted nibble CRC in MIPS-I model against independent zlib."""
import json
import zlib
import resident_loader as loader
import mips_model

def run():
    target=loader.exe(bytes(2048),0x80010000,0x80010000)
    contract={'chunks':[{'offset':0,'size':4,'crc':0}], 'aux_size':4,
      'aux_base':0x80200000, 'load':0x80010000,'size':2048,
      'header_crc':0,'body_crc':0,'aux_crc':0,
      'header_fields':[loader.word(target,o) for o in range(0x10,0x38,4)],
      'patches':[(0x80010000,0,0)],'entry':0x80010000,'init_entry':None}
    generated=loader.generate(contract)
    code={r['pc']:r['word'] for r in generated['rows']}
    results=[]
    for length in [0,1,2,15,16,256,257,2048]:
        data=bytes((i*73+31)&255 for i in range(length))
        machine=mips_model.Machine(code,generated['labels']['crc32'])
        for r in generated['rows']:
            machine.put(r['pc'],r['word'])
        for i,value in enumerate(data):machine.put(0x80020000+i,value,1)
        machine.r[4]=0x80020000;machine.r[5]=length;machine.r[31]=0x80001000
        steps=0
        while machine.pc!=0x80001000:
            machine.step();steps+=1
            assert steps < 100000
        assert machine.r[2]==zlib.crc32(data)
        assert not machine.load_hazards
        results.append({'bytes':length,'crc32':machine.r[2],'steps':steps})
    return {'status':'PASS','cases':results,'hardware_verified':False}

if __name__=='__main__': print(json.dumps(run(),indent=2))
