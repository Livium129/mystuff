/*
Essentially acts as a way to trigger Kert's memory point calculator without the program
*/

#include "filereader.h"
#include "memory.h"
#include "precision.h"
#include "mods.h"
#include "Slider.h"
#include "tweakvars.h"
#include <iostream>
#include <filesystem>


double calcMod(Beatmap beatmap, int combo); //CBA to make a .h file

double calcMod(Beatmap beatmap, int combo){
    ApplyMods(beatmap, combo);
    LoadFormulaVars();

    ApproximateSliderPoints(beatmap);
    BakeSliderData(beatmap);

    PrepareAimData(beatmap);
    PrepareTapData(beatmap);

    return CalculateMemory(beatmap);
}


int main(){
    std::ofstream writeFails("point_fails.txt"); //for any maps that break kert's calc/aren't std
    std::ofstream write_passes("points.csv"); //file name for the outputted points
    string maps_path = "F:/2026_04_01_osu_files"; //file location for your map directory

    //checks all maps for FL, HDFL, and HDHRFL combos
    std::vector<int> checkCombos = {MODS::FL, MODS::FL + MODS::HD, MODS::FL + MODS::HD + MODS::HR};
    string delim = "𛀁";

    //header for csv file (delimiter 𛀁 used since all text-based ascii characters are present in map names)
    write_passes << "id" << delim << "artist" << delim << "title" << delim << "mapper" << delim << "diffname" << delim << "htMem" << delim << "nmMem" << delim << "dtMem" << delim  << "modCase" << endl;

    for (int modCombo = 0; modCombo < checkCombos.size(); modCombo++){
        int mapCounter = 0;
        for (const auto & entry : filesystem::directory_iterator(maps_path)){
            string mapId = entry.path().string().substr(24, entry.path().string().find(".osu") - 24); //stupid but it works

            std::ifstream beatmapFile(entry.path());
            Beatmap beatmap;


            if (!FileReader::ParseBeatmap(beatmapFile, beatmap)){
                if(beatmap.format == -1){continue;}
                writeFails << "Fail Code 0: " << entry.path() << endl;
            }

            PrepareTimingPoints(beatmap);
            if (beatmap.bpmMin < 0.01 || beatmap.bpmMax > 300000){
                writeFails << "Fail Code 1: " << entry.path() << endl;
            }
            else{
                double mem = calcMod(beatmap, checkCombos[modCombo]);
                double htMem = calcMod(beatmap, checkCombos[modCombo] + MODS::HT);
                double dtMem = calcMod(beatmap, checkCombos[modCombo] + MODS::DT);

                write_passes << mapId << delim << beatmap.artist << delim << beatmap.title << delim << beatmap.creator << delim << beatmap.version << delim << htMem << delim << mem << delim << dtMem << delim << modCombo << endl;
            }
            beatmapFile.close();

            if(mapCounter % 500 == 0){
                cout << "finished calculating map " << mapCounter << " for mod combo " << modCombo << endl;
            }
            mapCounter++;
        }
    
        mapCounter = 0;
    }
    write_passes.close();
    writeFails.close();
    return 0;
}
