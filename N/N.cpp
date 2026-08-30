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

typedef long long ll;
const int mod = 998244353;
ll bp(ll b, ll e){
    ll r = 1;
    while(e){
        if(e&1) r = r * b % mod;
        b = b * b % mod;
        e/=2;
    }
    return r;
}

const int maxn = 1e6 + 99;
ll f[maxn], fi[maxn];

ll comb(int n, int k){
    if(k<0 or k>n) return 0;
    return f[n] * fi[n-k] % mod * fi[k] % mod;
}
int main(){
    cin.tie(0);
    cin.sync_with_stdio(0);
    f[0] = 1;
    forn(i,maxn-1) f[i+1] = f[i] * ll(i+1) % mod;
    fi[maxn-1] = bp(f[maxn-1],mod-2);
    dforn(i,maxn-1) fi[i] = fi[i+1] * ll(i+1) % mod;
    ll n,k,a;
    cin>>n>>k>>a;
    ll ans;
    if(n>2) ans = a * a % mod * bp(a-1,n-2-k) % mod * comb(int(n-2),int(k)) % mod;
    else ans = ll(k==0) * bp(a,n);
    cout<<ans<<endl; 
}