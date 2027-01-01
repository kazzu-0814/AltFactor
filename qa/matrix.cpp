#include <cstdint>
#include <windows.h>
#include "plugin2.h"
#include <filesystem>
#include <fstream>
#include <string>
namespace fs=std::filesystem;
static EDIT_HANDLE* api;
static fs::path dir;
static std::string data;
static std::ofstream logFile;
static bool ok;
static int n,phase,fps;
void inspect(EDIT_SECTION* e){
 if(!phase && !e->create_object_from_alias(data.c_str(),1,0,fps)){logFile<<"create failed"<<std::endl;return;}
 for(int j=0;j<2;j++){
  auto obj=e->find_object(1,j*2*fps);
  if(!obj){logFile<<"missing "<<j<<std::endl;return;}
  auto pos=e->get_object_layer_frame(obj);
  logFile<<n<<" "<<phase<<" "<<j<<" "<<pos.layer<<" "<<pos.start<<" "<<pos.end<<std::endl;
  auto alias=e->get_object_alias(obj);
  if(!alias)return;
  std::ofstream(dir/(std::to_string(n)+"-"+std::to_string(phase)+"-"+std::to_string(j)+".object"),std::ios::binary)<<alias;
  if(pos.layer!=1||pos.start!=2*fps*j||pos.end!=2*fps*j+fps-1)return;
 }
 ok=true;
}
void CALLBACK run(HWND,UINT,UINT_PTR id,DWORD){
 KillTimer(nullptr,id);
 if(!n)logFile.open(dir/"sdk.log");
 int count=0;
 std::ifstream(dir/"count")>>count;
 if(++n<=count)do{
  const int rates[]={24,25,30,50,60}; fps=rates[(n-1)%5];
  auto path=dir/(std::to_string(n)+".aup2");
  std::ifstream src(dir/"inputs"/(std::to_string(n)+".object"),std::ios::binary);
  data.assign(std::istreambuf_iterator<char>(src),{});
  logFile<<"create"<<std::endl;
  if(data.empty()||!api->create_project(1920,1080,fps,1,44100,{0,0,0,255},false))break;
  logFile<<"edit"<<std::endl;
  phase=0;ok=false;
  if(!api->call_edit_section(inspect)||!ok||!api->save_project_file(path.c_str()))break;
  logFile<<"open"<<std::endl;
  if(!api->create_project(1920,1080,fps,1,44100,{0,0,0,255},false)||!api->open_project_file(path.c_str(),false))break;
  phase=1;ok=false;
  if(!api->call_read_section(inspect)||!ok)break;
  logFile<<"reloaded "<<n<<std::endl;
  if(n<count){SetTimer(nullptr,0,500,run);return;}
 }while(false);
 logFile<<"done "<<n<<std::endl;
 logFile.close();
 return;
}
extern "C" __declspec(dllexport) void RegisterPlugin(HOST_APP_TABLE* host){
 wchar_t path[1024]={};
 if(!GetEnvironmentVariableW(L"AF_TEST_DIR",path,1024))return;
 dir=path;
 api=host->create_edit_handle();
 SetTimer(nullptr,0,6000,run);

}

