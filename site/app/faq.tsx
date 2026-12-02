import {
  Accordion,
  AccordionHeader,
  AccordionItem,
  AccordionPanel,
  AccordionTrigger,
} from "@ui-sdk/react/accordion"
import { faq } from "./content"

export function Faq() {
  return (
    <Accordion className="faq">
      {faq.map(([q, a]) => (
        <AccordionItem key={q} value={q} className="faq-item">
          <AccordionHeader>
            <AccordionTrigger className="faq-q">
              {q}
              <span aria-hidden="true" className="chev">
                +
              </span>
            </AccordionTrigger>
          </AccordionHeader>
          <AccordionPanel className="faq-a">
            <p>{a}</p>
          </AccordionPanel>
        </AccordionItem>
      ))}
    </Accordion>
  )
}
