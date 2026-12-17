/** Renders a trusted HTML snippet from our own content files (inline maths markup, <sub>, <b>). */
export function Html({html}: {html: string}) {
  return <span dangerouslySetInnerHTML={{__html: html}} />;
}
