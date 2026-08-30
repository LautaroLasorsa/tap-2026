#include <bits/stdc++.h>
#include <iomanip>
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

vector<vector<pair<int,int> > > g;
vector<int> costos;
int n,m;
deque<int> dq;
    
void bfs(int lev){
    vector<int> d(n,-1);
    d[0] = 0;
    dq.push_front(0);
    while(dq.size()){
        auto u = dq.front();
        dq.pop_front();
        for(auto [v, l] : g[u]){
            int dd = d[u] + (l>=lev);
            if(d[v]!=-1 and d[v]<=dd) continue;
            d[v] = dd;
            if(l>=lev) dq.pb(v);
            else dq.push_front(v);
        }
    }
    costos[lev] = d.back();
}
typedef double ld;
int main(){
    cin.tie(0);
    cin.sync_with_stdio(0);
    cin>>n>>m;
    g.resize(n);
    costos.resize(m);
    forn(i,m){
        int a,b;cin>>a>>b;
        a--,b--;
        g[a].pb({b,i});
        g[b].pb({a,i});
    }
    forn(i,m) bfs(i);
    cout<<setprecision(20)<<fixed;
    forn(k,m){
        ld ans = ld(m)/(k+1);
        forn(i,k+1){
            ans = min(ans, ld(costos[i])/(k-i+1));
        }
        cout<<ans<<"\n";
    }
}