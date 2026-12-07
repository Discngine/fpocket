#include "../headers/descriptors.h"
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
## FILE 					descriptors.c
## AUTHORS					P. Schmidtke and V. Le Guilloux
## LAST MODIFIED			01-04-08
##
## SPECIFICATIONS
##
##	This file is used to calculate descriptors using a set of atoms
##	and/or alpha spheres, using structures defined in atoms.c and
##	voronoi/voronoi_lst.c.
##
##	
##
## MODIFICATIONS HISTORY
##
##	09-02-09	(v)  Maximum distance between two alpha sphere added
##	29-01-09	(v)  Normalized density and polarity score added
##	21-01-09	(v)  Density descriptor Added
##	14-01-09	(v)  Some normalized descriptors added
##	28-11-08	(v)  Comments UTD + relooking + mean_asph_ray set to float -_-'
##	01-04-08	(v)  Added comments and creation of history
##	01-01-08	(vp) Created (random date...)
##	
## TODO or SUGGESTIONS
##
##  (v) Some descriptors need urgent improvement (amino-acids volume 
##	    score is the best example: maybe replace by the molecular weight 
##	    for example, although the way we use this kind of descriptors 
##		might not be relevant at all anyway...)
##	(v) Possible improvement:
##		Use the sorted structure to calculate the apolar density.

*/


/**
   ## FUNCTION: 
	allocate_s_desc 
  
   ## SPECIFICATION: 
	Allocate a descroptor structure
  
   ## PARAMETRES:
  
   ## RETURN:
	s_desc*
  
*/
s_desc* allocate_s_desc(void) 
{
	s_desc *desc = (s_desc*)my_malloc(sizeof(s_desc)) ;
	
	reset_desc(desc) ;
	return desc ;
}

/**
   ## FUNCTION: 
	reset_s_desc
  
   ## SPECIFICATION: 
	Reset descriptors to 0 values.
  
   ## PARAMETRES:
  
   ## RETURN:
	void
  
*/
void reset_desc(s_desc *desc)
{
    desc->hydrophobicity_score = 0.0 ;
    desc->volume_score = 0.0 ;
    desc->volume = 0.0 ;
    desc->prop_polar_atm = 0.0 ;
    desc->mean_asph_ray = 0.0 ;
    desc->masph_sacc = 0.0 ;
    desc->apolar_asphere_prop = 0.0 ;
    desc->mean_loc_hyd_dens = 0.0 ;
    desc->as_density = 0.0 ;
    desc->as_max_dst = 0.0 ;

    desc->flex = 0.0 ;
    desc->nas_norm = 0.0 ;
    desc->prop_asapol_norm = 0.0 ;
    desc->mean_loc_hyd_dens_norm = 0.0 ;
    desc->as_density_norm = 0.0 ;
    desc->polarity_score_norm = 0.0 ;
    desc->as_max_dst_norm = 0.0 ;

    desc->nb_asph = 0 ;
    desc->polarity_score  = 0 ;
    desc->charge_score = 0 ;

    desc->surf_apol_vdw=0.0;
    desc->surf_apol_vdw14=0.0;
    desc->surf_apol_vdw22=0.0;

    desc->surf_pol_vdw=0.0;
    desc->surf_pol_vdw14=0.0;
    desc->surf_pol_vdw22=0.0;

    desc->surf_vdw=0.0;
    desc->surf_vdw14=0.0;
    desc->surf_vdw22=0.0;

    desc->drug_score=0.0;
    desc->numResChain1=0;
    desc->numResChain2=0;
    desc->characterChain1=0;
    desc->characterChain2=0;
    desc->convex_hull_volume=0.0;
    int i ;
    for(i = 0 ; i < 20 ; i++) desc->aa_compo[i] = 0 ;
}

/**
   ## FUNCTION: 
	set_descriptors
  
   ## SPECIFICATION: 
	Set descriptors using a set of atoms with corresponding voronoi vertices.
	Current descriptors (need to be improved...) includes atom/AA based descriptors
	and voronoi vertice based descriptors.
	A word on several descriptors:
		- The "solvent accessibility" of a sphere (which is rather the buriedness
		  degree...) is defined as the distance of the barycenter of the sphere
		  (defined using the 4 contacted atoms) from the center of the sphere.
		- The mean_loc_hyd_dens is the mean value of apolar density calculated
		  for each vertice and defined in the next function (see comments or doc)
   
  
   ## PARAMETRES:
	@ s_atm **atoms         : The list of atoms
	@ int natoms            : The number of atoms
	@ s_vvertice **tvert : The list of vertices
	@ int nvert             : The number of vertices
	@ s_desc *desc          : OUTPUT: The descriptor structure to fill
  
   ## RETURN:
    void: s_desc is filled
  
*/
void set_descriptors(s_atm **atoms, int natoms, s_vvertice **tvert, int nvert,
					 s_desc *desc,int niter,s_pdb *pdb, int flag_do_expensive_calculations)
{
	/* Setting atom-based descriptors */
	set_atom_based_descriptors(atoms, natoms, desc, pdb->latoms, pdb->natoms) ;
            
	/* Setting vertice-based descriptors */
	if(! tvert) return ;

	float d = 0.0, vx, vy, vz, vrad,
		  masph_sacc = 0.0, /* Mean alpha sphere solvent accessibility */
		  mean_ashape_radius = 0.0,
		  as_density = 0.0, as_max_dst = -1.0,
		  dtmp = 0.0 ;

	int i, j,
		napol_neigh = 0,
		nAlphaApol = 0 ;
	
	float as_max_r = -1.0 ;

	s_vvertice *vcur = NULL,
			   *vc = NULL ;

	desc->mean_loc_hyd_dens = 0.0 ;
/*
                fprintf(stdout, "\nIn set descripotirs\n") ;
*/
	for(i = 0 ; i < nvert ; i++) {
		vcur = tvert[i] ;
/*
                fprintf(stdout, "Vertice %d: %d %f\n", i, vcur->id, vcur->ray) ;
*/
		if(vcur->ray > as_max_r) as_max_r = vcur->ray ;

		vx = vcur->x ; vy = vcur->y ; vz = vcur->z ; vrad = vcur->ray ;

		/* Calculate apolar density if necessary, and pocket density */
		j = 0 ;
		if(vcur->type == M_APOLAR_AS) {
			napol_neigh = 0 ;
			for(j = 0 ; j < nvert ; j++) {
				vc = tvert[j] ;

				/* Increment the number of apolar neighbor */
				if(vc != vcur && vc->type == M_APOLAR_AS &&
				   dist(vx, vy, vz, vc->x, vc->y, vc->z)-(vc->ray + vrad) <= 0.) {
					napol_neigh += 1 ;
				}

				/* Update density by the way... */
				if(j > i) {
					dtmp = dist(vcur->x, vcur->y, vcur->z,
								vc->x, vc->y, vc->z);
					
					if(dtmp > as_max_dst) as_max_dst = dtmp ;
					as_density += dtmp ;
				}
			}
			desc->mean_loc_hyd_dens += (float) napol_neigh ;
			nAlphaApol += 1 ;
		}
		else {
			/* Update density */
			for(j = i+1 ; j < nvert ; j++) {
				dtmp = dist(vcur->x, vcur->y, vcur->z,
							tvert[j]->x, tvert[j]->y, tvert[j]->z) ;
				
				if(dtmp > as_max_dst) as_max_dst = dtmp ;
				as_density += dtmp ;
			}
		}

		mean_ashape_radius += vcur->ray ;
		/* Estimating solvent accessibility of the sphere */
		d = dist(vcur->x, vcur->y, vcur->z,
				 vcur->bary[0], vcur->bary[1], vcur->bary[2]) ;
		masph_sacc += d/vcur->ray ;
	}


	if(nAlphaApol>0) desc->mean_loc_hyd_dens /= (float)nAlphaApol ;
        
	else desc->mean_loc_hyd_dens= 0.0;

            if(flag_do_expensive_calculations) {

            set_ASA(desc, pdb, tvert, nvert);
            desc->volume = get_verts_volume_ptr(tvert, nvert, niter,-1.6) ;
            desc->convex_hull_volume = get_convex_hull_volume(tvert,nvert);
        }
        /*set_ASA(desc,pdb, atoms, natoms, tvert, nvert);*/
        
        
	desc->as_max_dst = as_max_dst ;
	desc->apolar_asphere_prop = (float)nAlphaApol / (float)nvert ;
	desc->masph_sacc =  masph_sacc / nvert ;
	desc->mean_asph_ray = mean_ashape_radius / (float)nvert ;
	desc->nb_asph = nvert ;
	/* A pocket with a single alpha sphere has no pair of spheres: no density
	 * and no maximum distance (0/0 gave NaN). The number of pairs is computed
	 * in floating point, nvert*nvert overflows an int for large pockets. */
	if(nvert < 2) {
		desc->as_density = 0.0 ;
		desc->as_max_dst = 0.0 ;
	}
	else desc->as_density = as_density / ((float)nvert * ((float)nvert - 1.0) * 0.5) ;

	desc->as_max_r = as_max_r ;
        if (nvert==0){
            desc->apolar_asphere_prop=0.0;
            desc->masph_sacc=0.0;
            desc->mean_asph_ray=0.0;
            desc->as_density=0.0;
        }
        
}

/**
   ## FUNCTION: 
	get_vert_apolar_density
  
   ## SPECIFICATION:
	Here we calculate the number of apolar vertices (vertices that contact at 
	least 3 atoms having their electronegativity > 2.7) that lie within a range 
	of 0-r () from a given reference vertice, r being its own radius.
 
	It provides the apolar density for a given vertice, that will be used for
	the calculation of the total apolar density of the pocket, defined as the
	mean value of it.
  
   ## PARAMETRES:
	@ s_vvertice **tvert : The list of vertices
	@ int nvert             : The number of vertices
	@ s_vvertice *vert      : The reference vertice.
  
   ## RETURN:
	int: The apolar density as defined previously.
  
*/
int get_vert_apolar_density(s_vvertice **tvert, int nvert, s_vvertice *vert)
{
	int apol_neighbours = 0,
		i = 0 ;

	s_vvertice *vc = NULL ;

	float vx = vert->x, 
		  vy = vert->y,
		  vz = vert->z,
		  vray = vert->ray ;
	
	for(i = 0 ; i < nvert ; i++) {
		vc = tvert[i] ;
		if(vc != vert && vc->type == M_APOLAR_AS){
			if(dist(vx, vy, vz, vc->x, vc->y, vc->z)-(vc->ray + vray) <= 0.) {
				apol_neighbours += 1 ;
			}
		}
	}

	return apol_neighbours ;
}

int countResidues(s_atm *atoms, int natoms, char *chain){
    int i,
            n=0,
            nhet=0,     /* Hetero residues seen since the last ATOM residue */
            nres=0,
            curRes=-1;
    char curInsert='\0';
    s_atm *curatom = NULL ;
    for(i=0;i<natoms;i++){
        curatom = &(atoms[i]) ;
        if(!strcmp(curatom->chain,chain) ){
            /* A new residue starts when the residue number or the insertion
             * code changes (52 and 52A are two residues). */
            if(nres==0 || curRes!=curatom->res_id || curInsert!=curatom->pdb_insert){
                curRes=curatom->res_id;
                curInsert=curatom->pdb_insert;
                nres+=1;
                /* Hetero residues count when ATOM residues of the chain follow
                 * them (modified residues such as MSE), not the ligands and
                 * cofactors that come after the last residue of the chain. */
                if(!strncmp(curatom->type,"HETATM",6)) nhet+=1;
                else {
                    n+=nhet+1;
                    nhet=0;
                }
            }
        }
    }
    /* A chain made of hetero groups only: count them. */
    return (n>0) ? n : nhet;
}



/**
   ## FUNCTION:
	set_atom_based_descriptors
  
   ## SPECIFICATION:
	Update atomic descriptors of the pocket for the given atom. Here, we just
	update mean bfactor, electronegativity, amino-acids scores...
  
   ## PARAMETRES:
	@ s_atom *atoms : The atoms
	@ int natoms    : Number of atoms
	@ s_desc *desc  : OUTPUT : The descriptor structure to fill
  
   ## RETURN:
	void
  
*/
void set_atom_based_descriptors(s_atm **atoms, int natoms, s_desc *desc,s_atm *all_atoms, int all_natoms)
{

	s_atm *curatom = NULL ;
        s_atm *firstatom = NULL;
	int i, j,
                curChar = 0, 
		res_ids[natoms],	/* Index of the first atom of each residue contacting the pocket (maximum natoms) */
		nb_res_ids = 0 ;	/* Current number of residus */

	int nb_polar_atm = 0 ;
        char *curChainName = (char*)my_malloc(255*sizeof(char));
        
        if(atoms && natoms>1){
            firstatom=atoms[0];
            desc->interChain=0;

            if(element_in_std_res(firstatom->res_name))             desc->characterChain1=0;
            else if(element_in_nucl_acid(firstatom->res_name))      desc->characterChain1=1;
            else if(element_in_kept_res(firstatom->res_name))       desc->characterChain1=2;
            strcpy(desc->nameChain1,firstatom->chain);
            strcpy(curChainName,firstatom->chain);
            desc->numResChain1 = countResidues(all_atoms,all_natoms,firstatom->chain);

            for(i = 0 ; i < natoms ; i++) {
                    curatom = atoms[i] ;
                    if(curatom!=firstatom){
                        if(strcmp(curatom->chain,firstatom->chain)!=0 && desc->interChain < 1) {
                            desc->interChain = 1;
                            if(!desc->numResChain2){
                                desc->numResChain2 = countResidues(all_atoms,all_natoms,curatom->chain);
                                strcpy(curChainName,curatom->chain);
                            }
                        }

                        if(element_in_std_res(curatom->res_name)){
                            curChar=0;
                            //strcpy(curChainName,curatom->chain);
                        }
                        else if(element_in_nucl_acid(curatom->res_name)){
                            curChar=1;
                            //strcpy(curChainName,curatom->chain);
                        }
                        else if(element_in_kept_res(curatom->res_name)){
                            curChar=2;
                            //strcpy(curChainName,curatom->chain);
                        }
                        if(curChar!=desc->characterChain1){
                            desc->characterChain2=curChar;
                            //strcpy(curChainName,curatom->chain);
                        }
                    }
            /* Setting amino acid descriptor of the current atom */
            /* A residue is identified by its chain, number and insertion code:
             * A/391 and B/391, or 52 and 52A, are different residues. */
                    for(j = 0 ; j < nb_res_ids ; j++) {
                            if(atoms[res_ids[j]]->res_id == curatom->res_id &&
                               atoms[res_ids[j]]->pdb_insert == curatom->pdb_insert &&
                               strcmp(atoms[res_ids[j]]->chain, curatom->chain) == 0) break ;
                    }
                    if(j == nb_res_ids) {
                            set_aa_desc(desc, atoms[i]->res_name) ;
                            res_ids[nb_res_ids] = i ;
                            nb_res_ids ++ ;
                    }

            /* Setting atom descriptor */
                    desc->flex += curatom->bfactor ;
                    if(curatom->electroneg > 2.7)  nb_polar_atm += 1 ;
            }

            if(!desc->numResChain2) desc->numResChain2 = countResidues(all_atoms,all_natoms,curatom->chain);
            snprintf(desc->nameChain2, sizeof(desc->nameChain2), "%s", curChainName);

            /*fprintf(stdout,":%s:",desc->ligTag);*/
            desc->hydrophobicity_score = desc->hydrophobicity_score/ (float) nb_res_ids ;
            desc->volume_score = desc->volume_score / (float) nb_res_ids ;
			
            desc->flex /= natoms ;
            desc->prop_polar_atm = ((float) nb_polar_atm) / ((float) natoms) * 100.0 ;
        }
        else {
            desc->hydrophobicity_score=0.0;
            desc->volume_score=0.0;
            desc->flex=0.0;
            desc->prop_polar_atm=0.0;
        }

        my_free(curChainName);
}

/**
   ## FUNCTION: 
	set_aa_desc
  
   ## SPECIFICATION: 
	Set amino-acid based descriptors.
  
   ## PARAMETRES:
   @ s_desc *desc        : OUTPUT: Structure of descriptors to fill
   @ const char *aa_name : The amino acid name
  
   ## RETURN:
	s_desc*
  
*/
void set_aa_desc(s_desc *desc, const char *aa_name) 
{	
	int aa_idx = -1;
	char l1 = aa_name[0], 
		 l2 = aa_name[1], 
		 l3 = aa_name[2] ;

	/* Ok, lets use the less comparisons possible... (may be used in the aa.c
	 * file later!) 
	 * Only A, C, G, H, I, L, M, P, S, T and V possibility for the first letter:
	 **/
	switch(l1) {
		case 'A' : /* Either ALA, ASP, ASN or ARG */
			if(l2 == 'L') aa_idx = M_ALA_IDX ; 				/* ALA amino acid! */
			else if(l2 == 'R') aa_idx = M_ARG_IDX ; 		/* ARG amino acid! */
			else if(l2 == 'S' && l3 ==  'P') 
				aa_idx = M_ASP_IDX ;						/* ASP amino acid! */
			else aa_idx = M_ASN_IDX ; break ;				/* ASN amino acid! */
			
		case 'C' : aa_idx = M_CYS_IDX ; break ;				/* CYS amino acid! */
			
		case 'G' : /* Either GLU, GLY, or GLN, so just check the 3rd letter */
			if(l3 == 'U') aa_idx = M_GLU_IDX ; 				/* GLU amino acid! */
			else if(l3 == 'Y') aa_idx = M_GLY_IDX ; 		/* GLY amino acid! */
			else aa_idx = M_GLN_IDX ; break ;				/* GLN amino acid! */

		case 'H' : aa_idx = M_HIS_IDX ; break ;				/* HIS amino acid! */
		case 'I' : aa_idx = M_ILE_IDX ; break ;				/* ILE amino acid! */
			
		case 'L' : /* Either ALA, ASP, ASN or ARG */
			if(l2 == 'Y') aa_idx = M_LYS_IDX ; 				/* LYS amino acid! */
			else aa_idx = M_LEU_IDX ; break ;				/* LEU amino acid! */
			
		case 'M' : aa_idx = M_MET_IDX ; break ;				/* MET amino acid! */
		case 'P' : /* Either ALA, ASP, ASN or ARG */
			if(l2 == 'H') aa_idx = M_PHE_IDX ; 				/* PHE amino acid! */
			else aa_idx = M_PRO_IDX ; break ;				/* PRO amino acid! */

		case 'S' : aa_idx = M_SER_IDX ; break ;				/* SER amino acid! */

		case 'T' : /* Either ALA, ASP, ASN or ARG */
			if(l2 == 'H') aa_idx = M_THR_IDX ; 				/* THR amino acid! */
			else if(l2 == 'R') aa_idx = M_TRP_IDX ; 		/* TRP amino acid! */
			else aa_idx = M_TYR_IDX ; break ;				/* TYR amino acid! */

		case 'V' : aa_idx = M_VAL_IDX ; break ;				/* VAL amino acid! */

                default: /*fprintf(stderr, "! Amno acid %s does not exists!\n", aa_name) ;*/
			break ;
	}

	/* Ok now we have our amino acid, lets update statistics! */

	if(aa_idx != -1) {
		desc->aa_compo[aa_idx] ++ ;
		desc->hydrophobicity_score += get_hydrophobicity_score_from_idx(aa_idx) ;
		desc->polarity_score += get_polarity_from_idx(aa_idx) ;
		desc->volume_score += get_volume_score_from_idx(aa_idx) ;
		desc->charge_score += get_charge_from_idx(aa_idx) ;
	}
}

