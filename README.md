# KBE_Godot_SDK
A Godot client plugin implemented in pure GDScript, fully compatible with the latest KBEngine and KBELab.

#### 用法：测试脚本已经写好，修改内置的引擎启动参数，直接运行场景就可以登陆
要注意把KBEMain脚本设置为全局单例
<img width="3840" height="2068" alt="e41dbc2b75bf4209b10deb951fd74ba5" src="https://github.com/user-attachments/assets/2ffdac1f-48d7-4711-8a96-1430c04ca9e1" />

目前支持功能有限，喜欢的话帮忙点个star，后续会持续完善

以下为特性支持表：
v0.1.0  初版，完整实现正常协议收发，几乎1：1复刻其他引擎客户端协议，但是部分拓展功能没有实现，可以正常使用了
| 特性 | 是否支持 |
| -- | ---- |
|登录服务器|√|
|UDP协议|X|
|通讯加密|X|
|SDK脚本化生成|X|
| 多线程 |X|
