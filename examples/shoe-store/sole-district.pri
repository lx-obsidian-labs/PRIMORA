# SOLE DISTRICT - a native PRIMORA website project
site "SOLE DISTRICT"
    theme "streetwear"
        color primary "#D6FF3F"
    end

    component "StoreHeader" (brand, home_route, shop_route, contact_route)
        header "{{brand}}"
            nav "Main navigation"
                link "Home" to "{{home_route}}"
                link "Shop" to "{{shop_route}}"
                link "Contact" to "{{contact_route}}"
            end
        end
    end

    component "StoreFooter" (brand, tagline, action_label, action_route)
        footer
            text "{{brand}} - {{tagline}}"
            link "{{action_label}}" to "{{action_route}}"
        end
    end
    page "Home" at "/"
        description "Discover SOLE DISTRICT footwear: everyday comfort, clean streetwear silhouettes and versatile styles."
        use "StoreHeader" brand "SOLE DISTRICT" home_route "/" shop_route "/shop" contact_route "/contact"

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

        use "StoreFooter" brand "SOLE DISTRICT" tagline "Find your pace. © 2026." action_label "Contact us" action_route "/contact"
    end

    page "Shop" at "/shop"
        description "Explore the SOLE DISTRICT shoe collection and enquire about sizes, colours and availability."
        use "StoreHeader" brand "SOLE DISTRICT" home_route "/" shop_route "/shop" contact_route "/contact"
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
        use "StoreFooter" brand "SOLE DISTRICT" tagline "Sample prices only. Confirm actual inventory and prices." action_label "Back home" action_route "/"
    end

    page "Contact" at "/contact"
        description "Contact SOLE DISTRICT for help with shoe sizes, colours, stock and delivery enquiries."
        use "StoreHeader" brand "SOLE DISTRICT" home_route "/" shop_route "/shop" contact_route "/contact"
        section "Contact the store"
            container narrow
                heading 1 "LET'S TALK SHOES."
                text "Ask us about sizes, colours, stock or delivery."
                button "Email the store" to "mailto:hello@example.com"
            end
        end
        use "StoreFooter" brand "SOLE DISTRICT" tagline "Find your pace." action_label "Browse shoes" action_route "/shop"
    end
end
