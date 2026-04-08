import './FormattedContent.css';

/**
 * Parses simple markdown for images `![image](url)` and videos `Video: url`
 * and renders them as standard HTML elements. Text is rendered as string blocks.
 */
function FormattedContent({ content, previewMode = false }) {
  if (!content) return null;

  const regex = /(!\[image\]\((.*?)\)|Video:\s*(.*?)(?=\n|$))/gi;
  
  const parts = [];
  let lastIndex = 0;
  let match;

  while ((match = regex.exec(content)) !== null) {
    if (match.index > lastIndex) {
      parts.push({ type: 'text', content: content.slice(lastIndex, match.index) });
    }

    if (match[1].toLowerCase().startsWith('![')) {
      parts.push({ type: 'image', url: match[2] });
    } else {
      parts.push({ type: 'video', url: match[3].trim() });
    }

    lastIndex = regex.lastIndex;
  }

  if (lastIndex < content.length) {
    parts.push({ type: 'text', content: content.slice(lastIndex) });
  }

  return (
    <div className={`formatted-content ${previewMode ? 'formatted-content--preview' : ''}`}>
      {parts.map((part, index) => {
        if (part.type === 'text') {
           const trimmed = part.content.trim();
           if (!trimmed) return null;
           return <p key={index} className="formatted-text">{trimmed}</p>;
        }
        if (part.type === 'image') {
           return (
             <img 
               key={index} 
               src={part.url} 
               alt="Post media" 
               className="formatted-media formatted-image" 
               loading="lazy" 
             />
           );
        }
        if (part.type === 'video') {
           return (
             <video 
               key={index} 
               src={part.url} 
               controls 
               className="formatted-media formatted-video" 
               preload="metadata" 
             />
           );
        }
        return null;
      })}
    </div>
  );
}

export default FormattedContent;
