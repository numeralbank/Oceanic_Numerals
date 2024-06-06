
# for future - separate code for packages and library loading
install.packages("mapdata")

library(ggplot2)
library(viridis)
library(ggplot2)
library(maps)
library(mapdata)
library(dplyr)
library(readr)
library(dplyr)
library(phytools)


# pacific center
world_pacific_center <- map_data('world', xlim=c(78,255), ylim=c(-56,77))

pacific_countries1 <- c("Brunei", "Cambodia", "Chile", "China", "Cook Islands", "East Timor", "Fiji", "French Polynesia", "Guam", "Hawaii", "Indonesia", "Kiribati", "Marshall Islands", "Mayotte", "Micronesia", "Myanmar", "Nauru", "New Caledonia", "New Zealand", "Niue", "Northern Mariana Islands", "Palau", "Papua New Guinea", "Philippines", "Samoa", "Solomon Islands", "Suriname", "Taiwan", "Thailand", "Tokelau", "Tonga", "Tuvalu", "Vanuatu", "Viet Nam", "Wallis", "Futuna", "Australia")


pacific <- world_pacific_center %>%
  filter(region %in% pacific_countries1)


# Numerals data 



# read the files for dual and co - first 
#decimal <- read_tsv("numeralbank-analysed/etc/bases.tsv")

dec.for.map <- df_23[, c("glottocode", "taxon", "BASES")]

languages <- read.csv("~/Documents/git/glottolog-cldf/cldf/languages.csv", stringsAsFactors = FALSE) 


languages <- languages[, c("Glottocode", "Longitude", "Latitude")] %>% rename(glottocode = Glottocode)

dec_map <- left_join(dec.for.map, languages, by = "glottocode")


dec_map$BASES <- trimws(dec_map$BASES )



dec_map %>%
  filter(Longitude <= -32) %>% 
  mutate(Longitude = Longitude + 360) -> west_of_greenwhich

dec_map %>% 
  filter(is.na(Longitude)) -> dual3_is_na

dec_map %>% 
  filter(Longitude >= -32) %>% 
  full_join(west_of_greenwhich) %>% 
  full_join(dual3_is_na) -> dec_map.shifted

dec_map.shifted <- dec_map %>% 
  mutate(Longitude = if_else(Longitude <= -32, Longitude + 360, Longitude))


dec_map.shifted$BASES <- as.numeric(dec_map.shifted$BASES)


dec_map.shifted$BASES <- as.factor(dec_map.shifted$BASES)



dual3_plot <- ggplot() + 
  coord_fixed() +
  geom_polygon(data = pacific, aes(x=long, y=lat,group=group),
               colour="antiquewhite", 
               fill="antiquewhite") + 
  geom_point(data = dec_map.shifted, aes(x=Longitude, y=Latitude))+
  geom_text(data = dec_map.shifted, mapping = aes(x = Longitude, y = Latitude, color = factor(BASES)), label = "\u25D6", size=4, family = "Arial Unicode MS") +
  geom_text(data = dec_map.shifted, mapping = aes(x = Longitude, y = Latitude, color = factor(BASES)), label = "\u25D7", size=4, family = "Arial Unicode MS") + 
  theme_bw() +
  scale_color_manual(values = c("Decimal" = "#F60E0E", "Decimal_modified" = "#F5DE12", "Quinary"= "#121111", "Quaternary" = "#12F521", "Binary" = "#1237F5" )) +
  theme(panel.grid.major = element_blank(),
        panel.grid.minor = element_blank(),
        axis.title.x=element_blank(),
        axis.title.y=element_blank(),
        axis.line = element_blank(),
        legend.position="bottom",
        panel.border = element_blank(), 
        panel.background = element_rect(fill = "white"),
        axis.text.x = element_blank(),  
        axis.text.y = element_blank(),  
        axis.ticks = element_blank(),
        text=element_text(size=14)) + 
  labs(color = "Bases: ", )


# to do - just remove the legend and plot also - decimal modified with quaternary 

print(dual3_plot)

ggsave("Maps/Dual_Classifier.png", plot = dual3_plot, width = 90, height = 50, units = "cm")




ggplot(data = dec_map.shifted) + 
  geom_bar(mapping = aes(x = BASES, colour = BASES))
ggplot(data = dec_map.shifted) + 
  geom_bar(mapping = aes(x = BASES, fill = BASES))+
  theme_bw() +
  scale_color_manual(values = c("Decimal" = "#F60E0E", "Decimal_modified" = "#F5DE12", "Quinary"= "#121111", "Quaternary" = "#12F521", "Binary" = "#1237F5" ))


ggplot(data = dec_map.shifted) + 
  geom_bar(mapping = aes(x = BASES, fill = BASES)) +
  theme_bw() +
  scale_fill_manual(values = c("Decimal" = "#F60E0E", 
                               "Decimal_modified" = "#F5DE12", 
                               "Quinary"= "#121111", 
                               "Quaternary" = "#12F521", 
                               "Binary" = "#1237F5"))+
  theme(legend.position = "none")


# histogram for the tests that are really relevant for your own studies

# use actual names - decimal, vigesimal, etc. 
library(dplyr)

df_23 <- df_23 %>%
  mutate(BASES = case_when(
    BASES == 1 ~ "Decimal",
    BASES == 2 ~ "Decimal_modified",
    BASES == 3 ~ "Quinary",
    BASES == 4 ~ "Quaternary",
    BASES == 5 ~ "Binary",
    TRUE ~ as.character(BASES)  # Optionally handle other cases
  ))







df_3 <- df_2[, c("taxon", "decimal", "quinary")]
quinary.decimal.hist <- df_3 %>%
  gather(key = "Feature", value = "present", -taxon) %>%
  mutate(Feature = factor(Feature, levels = c("decimal", "quinary"))) %>%
  ggplot(aes(x = Feature, fill = present)) +
  geom_bar(stat = "count", width = 0.4) +
  scale_fill_manual(values = c("No" = "#ffe508", "Yes" = "#267e75")) +
  labs(x = "base",
       y = "languages") +
  theme_minimal()+
  theme_minimal() +
  coord_flip() +
  
  theme(panel.grid.major = element_blank(), panel.grid.minor = element_blank(),
        text = element_text(size = 14),  # Set text size (adjust as needed)
        legend.text = element_text(size = 14),  # Set legend text size
        axis.text = element_text(size = 14),  # Set axis text size
        plot.title = element_text(size = 16),  # Set title text size
        axis.title = element_text(size = 14)) + 
  guides(fill = guide_legend(title = NULL))

plot(quinary.decimal.hist)
