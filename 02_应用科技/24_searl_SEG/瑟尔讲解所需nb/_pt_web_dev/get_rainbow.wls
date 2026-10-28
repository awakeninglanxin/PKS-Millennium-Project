(* 从 Wolfram 内核直接取 ColorData["Rainbow"] 的逐点色值 *)
Print["BEGIN"];
Do[Print[ToString[InputForm[{x, List @@ ColorData["Rainbow"][x]}]]], {x, 0, 1, 1/100}];
Print["BEGIN-BG"];
Print[ToString[InputForm[List @@ ColorData["Rainbow"][50/100]]]];
Print["END"];
Exit[]
