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

int main(){
    cin.tie(0);
    cin.sync_with_stdio(0);
    int N; cin>>N;
    vector<int> A(N+1), B(N+1), pB(N+1);
    forn(i,N) cin>>A[i+1];
    forn(i,N) cin>>B[i+1];
    pB.back() = 2e9;
    dforn(i,N) pB[i] = min(pB[i+1],B[i+1]);
    int ans = -2e9;
    forn(i,N+1){
        ans = max(ans, min(A[i],pB[i]));
    }
    cout<<ans<<endl;
}