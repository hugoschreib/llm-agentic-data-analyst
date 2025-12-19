import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

interface MarkdownMessageProps {
  content: string;
  role: 'user' | 'assistant';
  images?: string[];
}

export function MarkdownMessage({ content, role, images = [] }: MarkdownMessageProps) {
  const textColorClass = role === 'user'
    ? 'text-white prose-headings:text-white prose-p:text-white prose-strong:text-white prose-li:text-white prose-ol:text-white prose-ul:text-white prose-code:text-white prose-a:text-white'
    : 'text-foreground prose-headings:text-foreground prose-p:text-foreground prose-strong:text-foreground prose-li:text-foreground prose-ol:text-foreground prose-ul:text-foreground prose-code:text-foreground prose-a:text-primary';

  const tableBorderClass = role === 'user' ? 'border-white/30' : 'border-border';
  const theadClass = role === 'user' ? 'bg-white/10' : 'bg-muted';
  const codeBgClass = role === 'user' ? 'bg-white/20' : 'bg-muted';

  return (
    <div className={`prose max-w-none text-sm ${textColorClass}`}>
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          table: ({ node, ...props }) => <div className="overflow-x-auto my-4"><table className={`min-w-full border-collapse border ${tableBorderClass}`} {...props} /></div>,
          thead: ({ node, ...props }) => <thead className={theadClass} {...props} />,
          th: ({ node, ...props }) => <th className={`border ${tableBorderClass} px-4 py-2 text-left font-bold`} {...props} />,
          td: ({ node, ...props }) => <td className={`border ${tableBorderClass} px-4 py-2`} {...props} />,
          a: ({ node, ...props }) => <a className="hover:underline font-bold" target="_blank" rel="noopener noreferrer" {...props} />,
          code: ({ node, ...props }) => {
            const isInline = !String(props.children).includes('\n');
            return <code className={`${isInline ? `${codeBgClass} px-1 py-0.5 rounded` : `block ${codeBgClass} p-2 rounded overflow-x-auto`}`} {...props} />
          },
          img: ({ node, src, alt, ...props }) => {
            if (typeof src === 'string' && src.startsWith('chart_index_')) {
              const index = parseInt(src.split('_').pop() || '0', 10);
              if (images && images[index]) {
                return (
                  <div className="my-4 rounded bg-white p-2 overflow-hidden border border-border shadow-sm">
                    <img src={`data:image/png;base64,${images[index]}`} alt={alt || "Generated Chart"} className="max-w-full h-auto mx-auto rounded" />
                  </div>
                );
              }
            }
            return null;
          }
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
}
