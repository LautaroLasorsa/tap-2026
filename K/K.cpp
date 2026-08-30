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
    int n; cin>>n;
    forn(i,n) {
        int v; cin>>v;
        cout<<(v*5)%9<<" ";
    }
    cout<<"\n";
}