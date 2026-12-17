import {Text} from '@astryxdesign/core/Text';
import {site} from '../lib/content';

export function SiteFooter() {
  return (
    <footer className="site-foot">
      <Text type="supporting" size="sm" as="p">
        <Text weight="semibold">{site.title}</Text> · independent study notes for {site.course}. All diagrams and
        examples are original work made for learning, not affiliated with the university, the instructor or any
        textbook publisher. Cross-check with your lecture slides and textbook.
      </Text>
    </footer>
  );
}
