/* check_comm.c: for each 8x8 table in tables.bin, report whether P(S) is commutative
   (P(S) commutative <=> S commutative, since {x}{y} = {xy}). Exact, no hashing. */
#include <stdio.h>
#include <stdint.h>
int main(void){ FILE*f=fopen("tables.bin","rb"); uint8_t T[64]; int k=0;
  while(fread(T,1,64,f)==64){ int comm=1, wx=-1, wy=-1;
    for(int x=0;x<8;x++)for(int y=0;y<8;y++) if(T[x*8+y]!=T[y*8+x]&&comm){comm=0;wx=x;wy=y;}
    printf("table %d: S %s", k, comm?"commutative":"NOT commutative");
    if(!comm) printf(" (x=%d y=%d: xy=%d yx=%d)", wx, wy, T[wx*8+wy], T[wy*8+wx]); printf("\n"); k++; } }
