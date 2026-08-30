#include <bits/stdc++.h>
using namespace std;

#define forsn(i,s,n) for(int i = int(s);i<int(n);i++)
#define dforsn(i,s,n) for(int i = int(n)-1;i>=int(s);i--)
#define forn(i,n) forsn(i,0,n)
#define dforn(i,n) dforsn(i,0,n)

#define pb push_back
#define mp make_pair
#define fst first 
#define snd second 

#define DBG(x) cout<<#x<<" = "<<(x)<<endl;
#define ALL(x) (x).begin(), (x).end()
#define SZ(x) int((x).size())

template<class x> ostream & operator<<(ostream & out, vector<x> v){
    out<<"[ ";
    for(auto y : v) out<<y<<" ";
    out<<" ]";
    return out;
}

const int maxn = 1020;

typedef bitset<maxn> mask;

mask ini[maxn]; // ini[i][j] = true == (i,j) valido
mask fin[maxn]; // fin[i][j] = true == (j,i) valido
mask dif[maxn]; // dif[i][j] = true == s[i] != s[j]

mask dp[maxn]; // dp[i][j] => rango [i,j)

int main(){
    cin.tie(0);
    cin.sync_with_stdio(0);
    string s; cin>>s;
    int n = SZ(s);
    forn(i,n) forn(j,n){
        dif[i][j] = (s[i]!=s[j]);
    }
    forn(i,n+1){
        dp[i][i] = true;
        if(i) ini[i-1][i] = fin[i][i-1] = true;
    }

    for(int largo = 3;largo<=n;largo+=3){
        forn(L,n-largo+1){
            int R = L+largo;
            //DBG(L);
            for(int ii = 0;L+3*ii<R;ii++){
                int i = L + 3*ii+1;
                //DBG(L);
                //DBG(i);
                //DBG(dp[L+1][i]);
                //DBG(dif[L][i]);
                if(!dp[L+1][i]) continue;
                if(!dif[L][i]) continue;
                mask js = dif[L] & dif[i] & ini[i] & fin[R];
                
                // cout<<L<<" "<<R<<" : "<<i<<" : "<<js.count()<<endl;
                
                if(js.any()){
                    dp[L][R] = true;
                    if(L) ini[L-1][R] = fin[R][L-1] = true;
                    break;
                }
            }
            //cout<<s.substr(L,largo)<<" : "<<dp[L][R]<<endl;
        }
    }
    if(dp[0][n]) cout<<"S";
    else cout<<"N";
    cout<<endl;
}