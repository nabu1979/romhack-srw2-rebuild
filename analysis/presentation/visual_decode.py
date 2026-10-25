"""Bounded read-only decoder matching SRW2 native 0x80053e8c bit grammar."""
def decode(data,limit=4*1024*1024):
 pos=0;bits=0;mask=0;out=bytearray()
 def byte():
  nonlocal pos
  if pos>=len(data):raise ValueError('truncated source')
  v=data[pos];pos+=1;return v
 def bit():
  nonlocal bits,mask
  if not mask:bits=byte();mask=128
  v=bool(bits&mask);mask>>=1;return v
 while True:
  if bit():out.append(byte())
  else:
   if bit():
    a=byte();b=byte();x=a*256+b;delta=(x>>3)-8192;n=x&7
    if n:n+=2
    else:
     n=byte()
     if not n:return bytes(out),pos
     n+=1
   else:
    n=(int(bit())*2+int(bit()))+2;delta=byte()-256
   if delta>=0 or len(out)+delta<0:raise ValueError('bad backreference')
   for _ in range(n):out.append(out[len(out)+delta])
  if len(out)>limit:raise ValueError('output bound')
