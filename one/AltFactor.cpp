#include <windows.h>
#include <commdlg.h>
#include <string>
#include <vector>
#include <stdexcept>
#include "filter.h"
using std::wstring;
static constexpr auto key=L"Software\\AltFactor\\One";
static wstring path(){
 std::vector<wchar_t> p(32768); DWORD n=static_cast<DWORD>(p.size()*sizeof(wchar_t));
 if(RegGetValueW(HKEY_CURRENT_USER,key,L"App",RRF_RT_REG_SZ,nullptr,p.data(),&n)) return {};
 return p.data();
}
static wstring configure(HWND owner){
 std::vector<wchar_t> storage(32768);
 auto file=storage.data();
 OPENFILENAMEW of={sizeof of};
 of.hwndOwner=owner; of.lpstrFile=file; of.nMaxFile=32768;
 of.lpstrFilter=L"AltFactor\0AviUtl2FAT.App.exe\0"; of.Flags=OFN_FILEMUSTEXIST|OFN_NOCHANGEDIR;
 if(!GetOpenFileNameW(&of)) return {};
 if(CompareStringOrdinal(file+of.nFileOffset,-1,L"AviUtl2FAT.App.exe",-1,TRUE)!=CSTR_EQUAL) return {};
 if(RegSetKeyValueW(HKEY_CURRENT_USER,key,L"App",REG_SZ,file,(lstrlenW(file)+1)*sizeof(wchar_t)))
  MessageBoxW(owner,L"パスの保存に失敗しました",L"AltFactor",0);
 return file;
}
static wstring quote(const char* p){
 std::vector<wchar_t> w(32768);
 if(p && !MultiByteToWideChar(CP_ACP,0,p,-1,w.data(),32768)) throw std::runtime_error("path conversion");
 for(auto& c:w){if(!c)break;if(c==L'"')c=L'_';}
 wstring s=w.data();
 if(!s.empty()&&s.back()==L'\\')s+=L'\\';
 return L" \""+s+L"\"";
}
static BOOL callback(HWND h,UINT msg,WPARAM wp,LPARAM,void* edit,FILTER* fp) try {
 if(msg==WM_FILTER_INIT){
  const wchar_t* labels[]={L"AltFactorを開く",L"現在の素材を送る",L"接続状態",L"設定"};
  for(int i=0;i<4;i++)CreateWindowW(L"BUTTON",labels[i],WS_VISIBLE|WS_CHILD|WS_TABSTOP,
    6,6+32*i,230,28,h,(HMENU)(100+i),fp->dll_hinst,nullptr);
 }
 if(msg!=WM_COMMAND||HIWORD(wp)!=BN_CLICKED||LOWORD(wp)<100||LOWORD(wp)>103)return FALSE;
 int id=LOWORD(wp);
 if(id==103){configure(h);return FALSE;}
 auto exe=path();
 if(id==102){
  HANDLE m=OpenMutexW(SYNCHRONIZE,FALSE,L"Local\\AltFactor.Main");
  MessageBoxW(h,((m?L"本体起動中\n":L"本体未起動\n")+exe).c_str(),L"AltFactor",0);
  if(m)CloseHandle(m);
  return FALSE;
 }
 if(exe.empty()||GetFileAttributesW(exe.c_str())==INVALID_FILE_ATTRIBUTES)exe=configure(h);
 if(exe.empty())return FALSE;
 wstring cmd=L"\""+exe+L"\" --one";
 if(id==101){
  FILE_INFO info={},source={}; SYS_INFO sys={};
  int w=0,height=0,start=-1,end=-1,frame=-1,index=0,v=0;
  auto e=fp->exfunc;
  if(edit&&e->is_editing(edit)){
   e->get_file_info(edit,&info); e->get_sys_info(edit,&sys);
   e->get_frame_size(edit,&w,&height); frame=e->get_frame(edit);
   e->get_select_frame(edit,&start,&end);
   if(e->get_source_video_number(edit,frame,&index,&v)) e->get_source_file_info(edit,&source,index);
  }
  for(int n:{w,height,info.video_rate,info.video_scale,frame,start,end})cmd+=L" "+std::to_wstring(n);
  cmd+=quote(sys.project_name)+quote(sys.edit_name)+quote(source.name?source.name:info.name);
 }
 STARTUPINFOW si={sizeof si}; PROCESS_INFORMATION pi={};
 if(CreateProcessW(exe.c_str(),cmd.data(),nullptr,nullptr,FALSE,0,nullptr,exe.substr(0,exe.rfind(L'\\')).c_str(),&si,&pi)){
  CloseHandle(pi.hThread);CloseHandle(pi.hProcess);
 }else MessageBoxW(h,L"本体を起動できません。設定を確認してください。",L"AltFactor",MB_ICONERROR);
 return FALSE;
} catch(...){MessageBoxW(h,L"連携処理に失敗しました。素材のパスと空きメモリを確認してください。",L"AltFactor",MB_ICONERROR);return FALSE;}
extern "C" FILTER_DLL* __stdcall GetFilterTable(){
 static FILTER_DLL f={};
 static char name[]="AltFactor for AviUtl One",version[]="AltFactor for AviUtl One V2.0.6 RC7";
 f.flag=FILTER_FLAG_ALWAYS_ACTIVE|FILTER_FLAG_WINDOW_SIZE|FILTER_FLAG_EX_INFORMATION;
 f.name=name;f.information=version;f.x=250;f.y=145;f.func_WndProc=callback;
 return &f;
}
