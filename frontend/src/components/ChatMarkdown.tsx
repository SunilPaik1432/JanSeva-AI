import React from "react";

function inline(line: string) {
  return line.split(/(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\(https:\/\/[^\s)]+\))/gi).map((part, i) => {
    if (i % 2 === 0) return part;
    if (part.startsWith("**")) return <strong key={i}>{part.slice(2,-2)}</strong>;
    if (part.startsWith("`")) return <code key={i}>{part.slice(1,-1)}</code>;
    const split = part.indexOf("](");
    const url = part.slice(split+2,-1);
    return <a key={i} className="underline break-all" href={url} target="_blank" rel="noopener noreferrer">{part.slice(1,split)}</a>;
  });
}

export default function ChatMarkdown({text}: {text:string}) {
  const lines = text.replace(/\r/g,"").split("\n");
  const blocks: React.ReactNode[] = [];
  const cells = (s:string) => s.trim().replace(/^\||\|$/g,"").split("|");
  for (let i=0; i<lines.length; i++) {
    const line = lines[i];
    if (!line.trim()) continue;
    if (line.startsWith("```")) {
      const code = [];
      while (++i<lines.length && !lines[i].startsWith("```")) code.push(lines[i]);
      blocks.push(<pre key={i} className="overflow-auto rounded bg-slate-950 p-3 text-slate-100"><code>{code.join("\n")}</code></pre>);
    } else if (line.includes("|") && /^\s*\|?\s*:?-{3,}:?\s*\|[ :|-]*$/.test(lines[i+1] || "")) {
      const rows = [];
      i++;
      while (lines[i+1]?.includes("|")) rows.push(cells(lines[++i]));
      blocks.push(<div key={i} className="overflow-x-auto"><table><thead><tr>{cells(line).map((v,j)=><th className="border p-2" key={j}>{inline(v)}</th>)}</tr></thead>
        <tbody>{rows.map((row,k)=><tr key={k}>{row.map((v,j)=><td key={j} className="border p-2">{inline(v)}</td>)}</tr>)}</tbody></table></div>);
    } else if (/^#{1,6} /.test(line)) {
      blocks.push(<h3 key={i} className="font-bold text-base">{inline(line.replace(/^#+ /,""))}</h3>);
    } else if (/^\s*([-*+] |\d+\. )/.test(line)) {
      const ordered = /^\s*\d/.test(line);
      const pattern = ordered ? /^\s*\d+\. / : /^\s*[-*+] /;
      const List = ordered ? "ol" : "ul";
      const items = [line];
      while (pattern.test(lines[i+1] || "")) items.push(lines[++i]);
      blocks.push(<List key={i} className={ordered?"list-decimal ps-5":"list-disc ps-5"}>{items.map((item,k)=><li key={k}>{inline(item.replace(pattern,""))}</li>)}</List>);
    } else blocks.push(<p key={i}>{inline(line)}</p>);
  }
  return <div dir="auto" className="min-w-0 space-y-2 leading-7 [overflow-wrap:anywhere]">{blocks}</div>;
}
