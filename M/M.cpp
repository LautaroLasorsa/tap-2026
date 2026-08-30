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

const int maxn=2e5;
const int lar = 1<<18;
typedef long long ll;
ll cap[2*lar];
ll st[2*lar];

struct lazy{
    bool borrar;
    ll llenar;
};

lazy oper(lazy in, lazy pre){
    if(in.borrar) return in;
    pre.llenar += in.llenar;
    return pre;
}

lazy stl[2*lar];

ll eval(int i){
    if(stl[i].borrar) return stl[i].llenar;
    else return stl[i].llenar + st[i];
}

pair<int,int> partir_i(int i){
    return {i*2, i*2+1};
}

pair<lazy,lazy> partir(lazy u, int i){
    auto [izq, der] = partir_i(i);
    ll cder = cap[der] - eval(der);
    if(u.borrar) cder = cap[der];
    lazy lder{u.borrar, min(u.llenar, cder)};
    lazy lizq{u.borrar, u.llenar - lder.llenar};
    return {lizq,lder};
}

void push(int i){
    auto [izq,der] = partir_i(i);
    auto [lizq,lder] = partir(stl[i],i);
    stl[izq] = oper(lizq,stl[izq]);
    stl[der] = oper(lder, stl[der]);
    stl[i] = {0,0};
    st[i] = eval(izq) + eval(der);
}

void upd(lazy & u, int lu, int ru, int i = 1, int l = 0, int r = lar){
    if(lu<=l and r<=ru){
        ll ev = eval(i);
        ll c = cap[i]-ev;
        
        if(u.borrar) c = cap[i];
        c = min(c,u.llenar);
        stl[i] = oper({u.borrar,c},stl[i]);
    //    cout<<"lleno "<<i<<" = "<<l<<" "<<r<<" : "<<c<<" porque "<<ev<<" / "<<cap[i]<<" ahora "<<eval(i)<<endl;
        
        u.llenar -= c;
        return;
    }
    if(lu>=r or l>=ru) return;
    push(i);
    int m = (l+r)/2;

    upd(u,lu,ru,i*2+1,m,r);
    upd(u,lu,ru,i*2,l,m);
    st[i] = eval(i*2) + eval(i*2+1);
}

ll query(int lq, int rq, int i = 1, int l = 0, int r = lar){
    if(lq<=l and r<=rq) {
  //      cout<<i<<" = "<<l<<" "<<r<<" : "<<eval(i)<<endl;
        return eval(i);
    }
    if(lq>=r or l>=rq) return 0ll;
    push(i);
    int m = (l+r)/2;
    return query(lq,rq,i*2,l,m) + query(lq,rq,i*2+1,m,r);
}

int main(){
    cin.tie(0);
    cin.sync_with_stdio(0);
    int n,m ;
    cin>>n>>m;
    cap[lar] = 1ll<<60;
    forn(i,n) cin>>cap[lar+i+1];
    dforn(i,lar) cap[i] = cap[i*2] + cap[i*2+1];
    while(m--){
        int t, a, b;
        cin>>t>>a>>b;
        if(t==1){
            lazy u{false,b}; 
            upd(u,0,a+1);
        //    DBG(u.llenar);
        //    assert(u.llenar==0);
        }else{
            cout<<query(a,b+1)<<"\n";
            lazy u{true,0ll};
            upd(u,a,b+1);
        }
    }
}