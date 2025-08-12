# K12-CN-Textbook-Tool

## 项目简介

[K12-CN-Textbook](https://github.com/howdy213/K12-CN-Textbook)的衍生项目，存放可用于K12-CN-Textbook的各种工具

## 说明

- check 验证pdf完整性
- diff 从GitHub拉取文件列表，对比是否下载完全
- find-duplicate 查找重复(文件夹，文件)组
- split/merge 拆分/拼接pdf，拆分后仍然可用
- split-bin/merge-bin 二进制拆分/拼接，专用于普通拆分后文件大小依然大于80MB的文件（极少数）
- 可以通过[gitload](https://github.com/howdy213/gitload)批量下载文件

## 其他途径

- [教育部教材链接](https://www.gov.cn/xinwen/2020-02/14/content_5478551.htm)
- [国家中小学智慧教育平台](https://basic.smartedu.cn/)
- [下载工具tchMaterial-parser](https://github.com/happycola233/tchMaterial-parser)

## 许可证

由于程序使用了PyMuPDF库，项目遵循[AGPL v3.0](https://www.gnu.org/licenses/agpl-3.0.txt)许可证发布

详见LICENSE文件