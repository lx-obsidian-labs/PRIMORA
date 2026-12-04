# SOLE DISTRICT - a native PRIMORA website project
site "SOLE DISTRICT"
    theme "streetwear"
        color primary "#D6FF3F"
    end

    page "Home" at "/"
        description "Discover SOLE DISTRICT footwear: everyday comfort, clean streetwear silhouettes and versatile styles."
        header "SOLE DISTRICT"
            nav "Main navigation"
                link "Home" to "/"
                link "Shop" to "/shop"
                link "Contact" to "/contact"
            end
        end

        section "Hero"
            container wide
                text "FOOTWEAR • STREET CULTURE • EVERYDAY COMFORT"
                heading 1 "MAKE EVERY STEP COUNT."
                text "Fresh silhouettes. Everyday comfort. A street-ready look that moves with you."
                button "Explore the collection" to "/shop"
            end
        end

        section "The SOLE standard"
            grid min 16rem
                card "Everyday comfort"
                    text "Shoes selected for long days, quick trips and everything in between."
                end
                card "Street-ready style"
                    text "Clean designs and versatile looks for your personal style."
                end
                card "A better fit"
                    text "Contact our team for help choosing your size and style."
                end
            end
        end

        footer
            text "SOLE DISTRICT - Find your pace. © 2026."
            link "Contact us" to "/contact"
        end
    end

    page "Shop" at "/shop"
        description "Explore the SOLE DISTRICT shoe collection and enquire about sizes, colours and availability."
        header "SOLE DISTRICT"
            nav
                link "Home" to "/"
                link "Shop" to "/shop"
                link "Contact" to "/contact"
            end
        end
        section "The collection"
            container wide
                heading 1 "STEP INTO YOUR STYLE."
                text "Explore the collection and enquire about sizes and availability."
                grid min 16rem
                    card "District Runner"
                        text "Everyday runner • Lightweight feel • Multiple sizes"
                        heading 3 "R 899"
                        button "Enquire about this shoe" to "/contact"
                    end
                    card "Street Low"
                        text "Low-top sneaker • Clean profile • Everyday styling"
                        heading 3 "R 1,099"
                        button "Enquire about this shoe" to "/contact"
                    end
                    card "Court Classic"
                        text "Court-inspired design • Versatile look • Multiple sizes"
                        heading 3 "R 1,299"
                        button "Enquire about this shoe" to "/contact"
                    end
                end
            end
        end
        footer
            text "Prices shown are sample content. Confirm actual inventory and prices."
            link "Back home" to "/"
        end
    end

    page "Contact" at "/contact"
        description "Contact SOLE DISTRICT for help with shoe sizes, colours, stock and delivery enquiries."
        header "SOLE DISTRICT"
            nav
                link "Home" to "/"
                link "Shop" to "/shop"
                link "Contact" to "/contact"
            end
        end
        section "Contact the store"
            container narrow
                heading 1 "LET'S TALK SHOES."
                text "Ask us about sizes, colours, stock or delivery."
                button "Email the store" to "mailto:hello@example.com"
            end
        end
        footer
            text "SOLE DISTRICT - Find your pace."
            link "Browse shoes" to "/shop"
        end
    end
end
