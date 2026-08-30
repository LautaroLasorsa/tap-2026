#include <algorithm>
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

vector<vector<int> > apps;
int n, m;    

int llenado_der(int x){
    int i = 0;
    while(i<n and x<m){
        if(SZ(apps[x])==0){
            x++;
            continue;
        }
        auto sig = lower_bound(ALL(apps[x]),i);
        if(sig==apps[x].end()) return x;
        i = (*sig)+1;
        x++;
    }
    return x;
}

int llenado_izq(int x){
    int i = n-1;
    while(i>=0 and x<m){
        if(SZ(apps[x])==0){
            x++;
            continue;
        }
        auto sig = lower_bound(apps[x].rbegin(),apps[x].rend(),i,[](int a, int b){return a>b;});
        if(sig==apps[x].rend()) return x;
        i = (*sig)-1;
        x++;
    }
    return x;
}

int main(){
    cin.tie(0);
    cin.sync_with_stdio(0);
    cin>>n>>m;
    m++;
    apps.resize(m);
    int cant = 0;
    forn(i,n){
        int x; cin>>x;
        if(SZ(apps[x]) == 0)cant++;
        apps[x].pb(i);
    }

    int sobres = 0;
    int x = 0;
    while(x!=m){
        while(x!=m and SZ(apps[x])==0) x++;
        if(x==m) break;
        sobres++;
        x = max(llenado_izq(x), llenado_der(x));
    }
    cout<<cant<<" "<<sobres<<"\n";
}