out = {};
Do[AppendTo[out, {x, List @@ ColorData["Rainbow"][x]}], {x, 0, 1, 1/100}];
Export["D://AAA我的文件//PKS_千禧难题_GitHub版//02_应用科技//24_searl_SEG//瑟尔讲解所需nb//_pt_web_dev//rb_out.txt", out, "Table"];
Exit[]
