
#include "../headers/fpout.h"
/*
 * Copyright <2012> <Vincent Le Guilloux,Peter Schmidtke, Pierre Tuffery>
 * Copyright <2013-2018> <Peter Schmidtke, Vincent Le Guilloux>

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

 */
/*

## GENERAL INFORMATION
##
## FILE 					fpout.h
## AUTHORS					P. Schmidtke and V. Le Guilloux
## LAST MODIFIED			28-11-08
##
## SPECIFICATIONS
##
##	Write output for fpocket.
##
## MODIFICATIONS HISTORY
##
##	12-02-09	(v)  No more pocket.info output (useless...)
##	15-12-08	(v)  Minor bug corrected (output dir in the current dir...)
##	28-11-08	(v)  Last argument of write_out_fpocket changed to char *
##					 Comments UTD
##	01-04-08	(v)  Added comments and creation of history
##	01-01-08	(vp) Created (random date...)
##	
## TODO or SUGGESTIONS
##
##	(v) Handle system command failure, clean!

*/

/**
   ## FUNCTION:
	write_out_fpocket
  
   ## SPECIFICATION:
	Output routine. See the documentation for more information.
  
   ## PARAMETRES:
 *  @ c_lst_pockets *pockets : All pockets found and kept.
 *  @ s_pdb *pdb : The (input) pdb structure
	@ char *pdbname          : Name of the pdb
  
   ## RETURN: 
	void
  
*/
extern char write_mode[10];
void write_out_fpocket(c_lst_pockets *pockets, s_pdb *pdb, char *pdbname)
{
   char pdb_code[350] = "";
   char pdb_path[350] = "";
   char out_path[350] = "";
   char out_path_tmp[350] = "";
   char pdb_out_path[350] = "";
   char info_out_path[350] = "";
   char mmcif_out_path[350] = "";
   char fout[350] = "";
   char command[370] = "";
   int status;

   if (pockets)
   {
      /* Extract path, pdb code... */
      strcpy(pdb_code, pdbname);
      extract_path(pdbname, pdb_path);
      remove_ext(pdb_code);
      remove_path(pdb_code);

      if (strlen(pdb_path) > 0)
         sprintf(out_path, "%s/%s_out", pdb_path, pdb_code);
      else
         sprintf(out_path, "%s_out", pdb_code);

      status = m_mkdir_p(out_path);
      if (status != 0)
      {
         fprintf(stderr, "! Cannot create the output directory %s: %s\n", out_path, strerror(errno));
         m_flag_error();
         return;
      }

      sprintf(out_path_tmp, "%s/%s", out_path, pdb_code);
      sprintf(pdb_out_path, "%s_out.pdb", out_path_tmp);

      sprintf(mmcif_out_path, "%s_out.cif", out_path_tmp);
      
      /* Write vmd and pymol scripts */
      sprintf(fout, "%s_out.pdb", pdb_code);
      write_visualization(out_path_tmp, fout);
      
      /* Writing full pdb */
      //printf("%s\n",write_mode);
      if(write_mode[0] == 'p' || write_mode[0] == 'b'){
      sprintf(pdb_out_path, "%s_out.pdb", out_path_tmp);

      write_pockets_single_pdb(pdb_out_path, pdb, pockets);
      }

      /*Writing full mmcif*/
      if(write_mode[0] == 'm' || write_mode[0] == 'b'){
      sprintf(mmcif_out_path, "%s_out.cif", out_path_tmp);
      write_pockets_single_mmcif(mmcif_out_path, pdb, pockets);
      }

      sprintf(info_out_path, "%s_info.txt", out_path_tmp);
      write_out_fpocket_info_file(pockets, info_out_path);

      sprintf(info_out_path, "%s_info.json", out_path_tmp);
      write_out_fpocket_info_json(pockets, info_out_path, pdbname);

      /* Writing pockets as a single pqr */
      sprintf(fout, "%s_pockets.pqr", out_path_tmp);
      write_pockets_single_pqr(fout, pockets);

      /* Writing individual pockets pqr */
      if (strlen(pdb_path) > 0)
         sprintf(out_path, "%s/%s_out", pdb_path, pdb_code);
      else
         sprintf(out_path, "%s_out", pdb_code);

      sprintf(out_path_tmp, "%s/pockets", out_path);
      status = m_mkdir(out_path_tmp);
      /*if(status != 0) {
			return ;
		}*/

      write_each_pocket(out_path_tmp, pockets);
   }
}
/**
   ## FUNCTION:
	write_out_fpocket_info_file

   ## SPECIFICATION:
        Writing the pocket information file to the output directory

   ## PARAMETRES:
 *  @ c_lst_pockets *pockets : All pockets found and kept.
 *  @ char *output_file_name : The filename of the output file

   ## RETURN:
	void

*/
void write_out_fpocket_info_file(c_lst_pockets *pockets, char *output_file_name)
{
   FILE *f = NULL;
   f = fopen(output_file_name, "w");
   if (f == NULL)
   {
      fprintf(stderr, "! Cannot write %s\n", output_file_name);
      m_flag_error();
      return;
   }
   node_pocket *pcur = NULL;
   s_desc *pdesc = NULL;
   int i = 0;
   if (pockets)
   {
      pcur = pockets->first;

      while (pcur)
      {
         pdesc = pcur->pocket->pdesc;
         fprintf(f, "Pocket %d :\n", i + 1);
         //            fprintf(f,"\tScore : \t\t\t%.3f\n",pcur->pocket->score);
         //            fprintf(f,"\tDruggability Score : \t\t%.3f\n",pdesc->drug_score);
         //            fprintf(f,"\tNumber of Alpha Spheres : \t%d\n",pcur->pocket->size);
         //            fprintf(f,"\tTotal SASA : \t\t\t%.3f\n",pdesc->surf_vdw14);
         //            fprintf(f,"\tPolar SASA : \t\t\t%.3f\n",pdesc->surf_pol_vdw14);
         //            fprintf(f,"\tApolar SASA : \t\t\t%.3f\n",pdesc->surf_apol_vdw14);
         //            fprintf(f,"\tVolume : \t\t\t%.3f\n",pdesc->volume);
         //            fprintf(f,"\tMean local hydrophobic density : %.3f\n",pdesc->mean_loc_hyd_dens);
         //            fprintf(f,"\tMean alpha sphere radius :\t%.3f\n",pdesc->mean_asph_ray);
         //            fprintf(f,"\tMean alp. sph. solvent access :  %.3f\n",pdesc->masph_sacc);
         //            fprintf(f,"\tApolar alpha sphere proportion : %.3f\n",pdesc->apolar_asphere_prop);
         //            fprintf(f,"\tHydrophobicity score:\t\t%.3f\n",pdesc->hydrophobicity_score);
         //            fprintf(f,"\tVolume score: \t\t\t %.3f\n",pdesc->volume_score);
         //            fprintf(f,"\tPolarity score:\t\t\t %d\n",pdesc->polarity_score);
         //            fprintf(f,"\tCharge score :\t\t\t %d\n",pdesc->charge_score);
         //            fprintf(f,"\tProportion of polar atoms: \t%.3f\n",pdesc->prop_polar_atm);
         //            fprintf(f,"\tAlpha sphere density : \t\t%.3f\n",pdesc->as_density);
         //            fprintf(f,"\tCent. of mass - Alpha Sphere max dist: %.3f\n",pdesc->as_max_dst);
         //            fprintf(f,"\tFlexibility : \t\t\t %.3f\n",pdesc->flex);
         fprintf(f, "\tScore : \t%.3f\n", pcur->pocket->score);
         fprintf(f, "\tDruggability Score : \t%.3f\n", pdesc->drug_score);
         fprintf(f, "\tNumber of Alpha Spheres : \t%d\n", pcur->pocket->size);
         fprintf(f, "\tTotal SASA : \t%.3f\n", pdesc->surf_vdw14);
         fprintf(f, "\tPolar SASA : \t%.3f\n", pdesc->surf_pol_vdw14);
         fprintf(f, "\tApolar SASA : \t%.3f\n", pdesc->surf_apol_vdw14);
         fprintf(f, "\tVolume : \t%.3f\n", pdesc->volume);
         fprintf(f, "\tMean local hydrophobic density : \t%.3f\n", pdesc->mean_loc_hyd_dens);
         fprintf(f, "\tMean alpha sphere radius :\t%.3f\n", pdesc->mean_asph_ray);
         fprintf(f, "\tMean alp. sph. solvent access : \t%.3f\n", pdesc->masph_sacc);
         fprintf(f, "\tApolar alpha sphere proportion : \t%.3f\n", pdesc->apolar_asphere_prop);
         fprintf(f, "\tHydrophobicity score:\t%.3f\n", pdesc->hydrophobicity_score);
         fprintf(f, "\tVolume score: \t %.3f\n", pdesc->volume_score);
         fprintf(f, "\tPolarity score:\t %d\n", pdesc->polarity_score);
         fprintf(f, "\tCharge score :\t %d\n", pdesc->charge_score);
         fprintf(f, "\tProportion of polar atoms: \t%.3f\n", pdesc->prop_polar_atm);
         fprintf(f, "\tAlpha sphere density : \t%.3f\n", pdesc->as_density);
         fprintf(f, "\tCent. of mass - Alpha Sphere max dist: \t%.3f\n", pdesc->as_max_dst);
         fprintf(f, "\tFlexibility : \t%.3f\n", pdesc->flex);
         fprintf(f, "\n");
         pcur = pcur->next;
         i++;
      }
   }
   else
   {
      fprintf(f, "No pockets found\n");
   }
   fclose(f);
}

/* Writes "key":value, or "key":null when the value is not a finite number
   (JSON has no NaN or Infinity). */
static void json_float(FILE *f, const char *key, double value)
{
   if (isfinite(value))
      fprintf(f, ",\n      \"%s\": %.4f", key, value);
   else
      fprintf(f, ",\n      \"%s\": null", key);
}

/* Writes s as a JSON string, escaping what JSON requires. */
static void json_string(FILE *f, const char *s)
{
   fputc('"', f);
   for (; *s; s++)
   {
      unsigned char c = (unsigned char)*s;
      if (c == '"' || c == '\\')
         fprintf(f, "\\%c", c);
      else if (c < 0x20)
         fprintf(f, "\\u%04x", c);
      else
         fputc(c, f);
   }
   fputc('"', f);
}

/**-----------------------------------------------------------------------------
   ## FUNCTION:
	write_out_fpocket_info_json

   ## SPECIFICATION:
	Writes the content of the _info.txt file as JSON, next to it, so that
	the pocket descriptors can be read without parsing the text layout.
	Pockets are listed in the same order and with the same numbering as in
	_info.txt; keys are the _info.txt labels in snake_case.

   ## PARAMETRES:
	@ c_lst_pockets *pockets  : All pockets found and kept (may be NULL).
	@ char *output_file_name  : Path of the JSON file to write.
	@ char *input_name        : Input structure, recorded in the file.

   ## RETURN:
	void
   -----------------------------------------------------------------------------
*/
void write_out_fpocket_info_json(c_lst_pockets *pockets, char *output_file_name, char *input_name)
{
   FILE *f = fopen(output_file_name, "w");
   node_pocket *pcur = NULL;
   s_desc *pdesc = NULL;
   int i = 0;

   if (f == NULL)
   {
      fprintf(stderr, "! Cannot write %s\n", output_file_name);
      m_flag_error();
      return;
   }

   fprintf(f, "{\n  \"fpocket_version\": \"%s\",\n  \"input\": ", M_FPOCKET_VERSION);
   json_string(f, input_name ? input_name : "");
   fprintf(f, ",\n  \"pockets\": [");

   if (pockets)
   {
      for (pcur = pockets->first; pcur; pcur = pcur->next, i++)
      {
         pdesc = pcur->pocket->pdesc;
         fprintf(f, "%s\n    {\n      \"pocket\": %d", i ? "," : "", i + 1);
         json_float(f, "score", pcur->pocket->score);
         json_float(f, "druggability_score", pdesc->drug_score);
         fprintf(f, ",\n      \"number_of_alpha_spheres\": %d", pcur->pocket->size);
         json_float(f, "total_sasa", pdesc->surf_vdw14);
         json_float(f, "polar_sasa", pdesc->surf_pol_vdw14);
         json_float(f, "apolar_sasa", pdesc->surf_apol_vdw14);
         json_float(f, "volume", pdesc->volume);
         json_float(f, "mean_local_hydrophobic_density", pdesc->mean_loc_hyd_dens);
         json_float(f, "mean_alpha_sphere_radius", pdesc->mean_asph_ray);
         json_float(f, "mean_alpha_sphere_solvent_access", pdesc->masph_sacc);
         json_float(f, "apolar_alpha_sphere_proportion", pdesc->apolar_asphere_prop);
         json_float(f, "hydrophobicity_score", pdesc->hydrophobicity_score);
         json_float(f, "volume_score", pdesc->volume_score);
         fprintf(f, ",\n      \"polarity_score\": %d", pdesc->polarity_score);
         fprintf(f, ",\n      \"charge_score\": %d", pdesc->charge_score);
         json_float(f, "proportion_of_polar_atoms", pdesc->prop_polar_atm);
         json_float(f, "alpha_sphere_density", pdesc->as_density);
         json_float(f, "alpha_sphere_max_pair_dist", pdesc->as_max_dst);
         json_float(f, "normalized_flexibility", pdesc->flex);
         /* names of these two values up to 4.2.4, kept for existing parsers */
         json_float(f, "center_of_mass_alpha_sphere_max_dist", pdesc->as_max_dst);
         json_float(f, "flexibility", pdesc->flex);
         fprintf(f, "\n    }");
      }
   }
   fprintf(f, "%s]\n}\n", i ? "\n  " : "");
   fclose(f);
}
/**-----------------------------------------------------------------------------
   ## FUNCTION:
	void write_out(c_lst_pockets *pockets)
   -----------------------------------------------------------------------------
   ## SPECIFICATION:
	Output routine.
   -----------------------------------------------------------------------------
*/
void write_out_fpocket_DB(c_lst_pockets *pockets, s_pdb *pdb, char *input_name) //s_fparams *params)
{
   char pdb_code[350] = "";
   char pdb_path[350] = "";
   char out_path[350] = "";
   char pdb_out_path[350] = "";
   char command[370] = "";

   if (pockets)
   {
      // Extract path, pdb code...
      strcpy(pdb_code, input_name);
      extract_path(input_name, pdb_path);
      remove_ext(pdb_code);
      remove_path(pdb_code);
      /*sprintf(out_path, "%s/%s_out", pdb_path, pdb_code) ;*/
      if (strlen(pdb_path) > 0)
         sprintf(out_path, "%s/%s_out", pdb_path, pdb_code);
      else
         sprintf(out_path, "%s_out", pdb_code);
      int status = m_mkdir_p(out_path);
      if (status != 0)
      {
         fprintf(stderr, "! Cannot create the output directory %s: %s\n", out_path, strerror(errno));
         m_flag_error();
         return;
      }
      // Writing full pdb
      sprintf(pdb_out_path, "%s_out.pdb", out_path);

      write_each_pocket_for_DB(out_path, pockets, pdb);
      //write_each_matrix(out_path,pockets);
   }
}

void write_descriptors_DB(c_lst_pockets *pockets, FILE *f)
{

   /*Todo adapt things here*/

   int n = 1;
   s_pocket *p;
   node_pocket *npcur;
   npcur = pockets->first;
   int r = 1, i;
   fprintf(f, "cav_id drug_score volume nb_asph inter_chain apol_asph_proportion mean_asph_radius "
              "as_density mean_asph_solv_acc mean_loc_hyd_dens flex hydrophobicity_score volume_score charge_score "
              "polarity_score a0_apol a0_pol af_apol af_pol n_abpa "
              "ala arg asn asp cys gln glu gly his ile leu lys met phe pro ser thr trp tyr val "
              "chain_1_type chain_2_type num_res_chain_1 "
              "num_res_chain_2 lig_het_tag name_chain_1 name_chain_2\n");
   while (npcur)
   {
      p = npcur->pocket;
      // python counter part         entry={"pdb_id":pdbFile,"cav_id":int(r[0]),"drug_score":r[1],"nb_asph":int(r[2]),"inter_chain":int(r[3]),"apol_asph_proportion":
      //float(r[4]),"mean_asph_radius":float(r[5]),"mean_asph_solv_acc":float(r[6]),"mean_loc_hyd_dens":float(r[7]),"flex":r[8],"hydrophobicity_score":float(r[9]),
      //"volume_score":float(r[10]),"charge_score":int(r[11]),"polarity_score":int(r[12]),"a0_apol":float(r[13]),"a0_pol":float(r[14]),"af_apol":float(r[15]),
      //"af_pol":float(r[16]),"n_abpa":int(r[17]),"ala":int(r[18]),"cys":int(r[19]),"asp":int(r[20]),"glu":int(r[21]),"phe":int(r[22]),"gly":int(r[23]),
      //"his":int(r[24]),"ile":int(r[25]),"lys":int(r[26]),"leu":int(r[27]),"met":int(r[28]),"asn":int(r[29]),"pro":int(r[30]),"gln":int(r[31]),"arg":int(r[32]),
      //"ser":int(r[33]),"thr":int(r[34]),"val":int(r[35]),"trp":int(r[36]),"tyr":int(r[37])}
      //entry={"pdb_id":pdbFile,"cav_id":int(r[0]),"chain_1_type":int(r[38]), "chain_2_type":int(r[39]), "num_res_chain_1":int(r[40]),"num_res_chain_2":int(r[41])}
      // entry={"pdb_id":pdbFile,"cav_id":int(r[0]),"lig_het_tag":str(r[42])}
      fprintf(f, "%d %.4f %.4f %d %d %.4f %.4f", r, p->pdesc->drug_score, p->pdesc->volume,
              p->pdesc->nb_asph, p->pdesc->interChain, (float)p->nAlphaApol / (float)p->pdesc->nb_asph, p->pdesc->mean_asph_ray);
      fprintf(f, " %.4f %.4f %.4f %.4f %.4f %.4f %d", p->pdesc->as_density, p->pdesc->masph_sacc, p->pdesc->mean_loc_hyd_dens, p->pdesc->flex, p->pdesc->hydrophobicity_score,
              p->pdesc->volume_score, p->pdesc->charge_score);
      fprintf(f, " %d %.4f %.4f %.4f %.4f %d", p->pdesc->polarity_score, p->pdesc->surf_apol_vdw14, p->pdesc->surf_pol_vdw14,
              p->pdesc->surf_apol_vdw22, p->pdesc->surf_pol_vdw22, p->pdesc->n_abpa);
      for (i = 0; i < 20; i++)
         fprintf(f, " %d", p->pdesc->aa_compo[i]);
      /* A blank chain name is written as "-", so that every row keeps the
       * same number of space-separated columns. */
      fprintf(f, " %d %d %d %d %s %s %s", p->pdesc->characterChain1, p->pdesc->characterChain2, p->pdesc->numResChain1, p->pdesc->numResChain2, p->pdesc->ligTag,
              p->pdesc->nameChain1[strspn(p->pdesc->nameChain1, " ")] ? p->pdesc->nameChain1 : "-",
              p->pdesc->nameChain2[strspn(p->pdesc->nameChain2, " ")] ? p->pdesc->nameChain2 : "-");
      //fprintf(f,"%s %s %s",p->pdesc->nameChain1,p->pdesc->nameChain2);
      fprintf(f, "\n");
      fflush(f);

      /* sprintf(filename,"pocket_%d.txt",n);
        f=fopen(filename,"w");
        fprintf(f,"probe apolar_surface polar_surface\n");

        int i;
        for(i=0;i<l;i++){
            fprintf(f,"%.3f %.3f %.3f\n",p->probe_size[i], p->apol_asa_probe[i],p->pol_asa_probe[i]);
        }
        fclose(f);*/
      npcur = npcur->next;
      n++;
      r++;
   }
}
