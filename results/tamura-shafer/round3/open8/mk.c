/* mk.c: decode gen8 codes (a=4,s=4,n=8) into Cayley tables; append parsed S_Sigma hex strings.
   Writes tables.bin (64 bytes per table) and a ts3-like record stream (rec[0]=n then 64 bytes) for tscert. */
#include <stdio.h>
#include <stdlib.h>
#include "../gen8/src/gen8fmt.h"
int main(int argc,char**argv){ /* args: code... then -s hexstring... */
  FILE*tb=fopen("tables.bin","wb"), *ts=fopen("records.ts","wb"); int mode=0;
  for(int i=1;i<argc;i++){ uint8_t T[8][8];
    if(!strcmp(argv[i],"-s")){mode=1;continue;}
    if(!mode){ ts3_expand(strtoull(argv[i],0,10),8,4,4,T); }
    else { const char*p=argv[i]; for(int x=0;x<8;x++){ for(int y=0;y<8;y++){ char c=*p++; T[x][y]= c<='9'?c-'0':c-'a'+10;} if(*p=='.')p++; } }
    printf("table %d:\n",i); for(int x=0;x<8;x++){for(int y=0;y<8;y++)printf("%d",T[x][y]);printf("\n");}
    fwrite(T,1,64,tb); uint8_t r=8; fwrite(&r,1,1,ts); fwrite(T,1,64,ts); }
  fclose(tb); fclose(ts); }
