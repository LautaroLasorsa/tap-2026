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

bool vocal(char c){
    for(char v : "AEIOU") if(v==c) return true;
    return false;
}

int main(){
    cin.tie(0);
    cin.sync_with_stdio(0);
    string s; cin>>s;
    string gas = "GAS";
    set<string> ans;
    forn(i,SZ(s)-4){
        string x = s.substr(i,5);
        if(x[0]==x.back() and vocal(x[0]) and x[1]=='G' and x[2]=='A' and x[3]=='S'){
            ans.insert(s.substr(0,i+1) + s.substr(i+5));
        }
    }
    if(SZ(ans)==0) cout<<"-";
    else if(SZ(ans)>1) cout<<"+";
    else cout<<*ans.begin();
    cout<<endl;
}