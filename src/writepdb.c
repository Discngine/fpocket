
#include "../headers/writepdb.h"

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
## FILE 					writepdb.c
## AUTHORS					P. Schmidtke and V. Le Guilloux
## LAST MODIFIED			02-12-08
##
## SPECIFICATIONS
##
##  Routine to write several data in the PDB/PQR format
##
## MODIFICATIONS HISTORY
##
##  02-12-08    (v)  Comments UTD
##	01-04-08	(v)  Added template for comments and creation of history
##	01-01-08	(vp) Created (random date...)
##	
## TODO or SUGGESTIONS
##
##  (v) Handle (unlakely) error when entries are actually writen (using fprinf)
##

*/
/**
   ## FUNCTION: 
	write_pdb_atom_line
  
   ## SPECIFICATION: 
	Write an atom in the following pdb format 2.3.
	
	COLUMNS      DATA TYPE        FIELD      DEFINITION
	
	1 -  6      Record name      "ATOM    "
	7 - 11      Integer          serial     Atom serial number.
	13 - 16      Atom             name       Atom name.
	17           Character        altLoc     Alternate location indicator.
	18 - 20      Residue name     resName    Residue name.
	22           Character        chainID    Chain identifier.
	23 - 26      Integer          resSeq     Residue sequence number.
	27           AChar            iCode      Code for insertion of residues.
	31 - 38      Real(8.3)        x          Orthogonal coordinates for X in 
											 Angstroms
	39 - 46      Real(8.3)        y          Orthogonal coordinates for Y in 
											 Angstroms
	47 - 54      Real(8.3)        z          Orthogonal coordinates for Z in 
											 Angstroms
	55 - 60      Real(6.2)        occupancy  Occupancy.
	61 - 66      Real(6.2)        tempFactor Temperature factor.
	77 - 78      LString(2)       element    Element symbol, right-justified.
	79 - 80      LString(2)       charge     Charge on the atom.

	The occupancy column holds the ABPA probability of the atom (abpa_prob,
	0 when abpa is not set) and the temperature factor column the bfactor
	argument, for which the callers pass a0 (the solvent accessible surface
	area of the atom); the occ argument is not written.
	write_mmcif_atom_line writes the same two quantities.
  
   ## PARAMETRES:
  
   ## RETURN:
  
*/

extern char read_mode;

void write_pdb_atom_line(FILE *f, const char rec_name[], int id, const char atom_name[],
						 char alt_loc, const char res_name[], const char chain[],
						 int res_id, const char insert, float x, float y, float z, float occ,
						 float bfactor, int abpa, const char *symbol, int charge, float abpa_prob)
{
	/* Example of pdb record: */
	/* Position:          1         2         3         4         5         6 */
	/* Position: 123456789012345678901234567890123456789012345678901234567890 */
	/* Record:   ATOM    145  N   VAL A  25      32.433  16.336  57.540  1.00 */

	/* Position: 6         7         8 */
	/* Position: 012345678901234567890 */
	/* Record:   0 11.92           N   */

	int status = 0;
	char id_buf[6] = "*****",
		 res_id_buf[5] = "****",
		 charge_buf[3] = "  ",
		 insert_buf = ' ';

	if(insert!=NULL) {
		insert_buf=insert;
	}
	
	/* Numbers that do not fit the columns are left as stars */
	if (id > -10000 && id < 100000)
		snprintf(id_buf, sizeof(id_buf), "%5d", id);
	else if (id >= 100000 && id <= 0xfffff)
		snprintf(id_buf, sizeof(id_buf), "%05x", id);

	if (res_id > -1000 && res_id < 10000)
		snprintf(res_id_buf, sizeof(res_id_buf), "%4d", res_id);
	else if (res_id >= 10000 && res_id < 65536)
		snprintf(res_id_buf, sizeof(res_id_buf), "%04x", res_id);

	alt_loc = (alt_loc == '\0') ? ' ' : alt_loc;

	if (charge == -1)
		sprintf(charge_buf, "  ");
	else
		sprintf(charge_buf, "%2d", charge);

	/*status = fprintf(f, "%-6s%5s %4s%c%-4s%c%4s%c   %8.3f%8.3f%8.3f%6.2f%6.2f          %2s%2s\n",
 						 rec_name, id_buf, atom_name, alt_loc, res_name, chain[0], 
 						 res_id_buf, insert, x, y, z, occ, bfactor, symbol, charge_buf);*/

	float finalabpa = 0.0;
	if (abpa)
		finalabpa = abpa_prob;

	/* The PDB format has one column for the chain and 8.3 coordinates: keep
	 * the columns in place and say once what cannot be represented. */
	static int warned_chain = 0,
			   warned_coord = 0;
	char chain_buf = (chain && chain[0] != '\0') ? chain[0] : ' ';
	/* The PDB format has 4 columns for the atom name: a longer one (mmCIF
	   input) is cut, so that the other columns stay in place. */
	char name_buf[5];
	if (strlen(atom_name) > 4)
	{
		static int warned = 0;
		if (!warned)
			fprintf(stderr, "! Warning: atom names longer than 4 characters are truncated in PDB output; mmCIF output (-w m) keeps them.\n");
		warned = 1;
		strncpy(name_buf, atom_name, 4);
		name_buf[4] = '\0';
		atom_name = name_buf;
	}

	if (!warned_chain && chain && strlen(chain) > 1)
	{
		warned_chain = 1;
		fprintf(stderr, "! PDB output: chain name %s is longer than one character, only its first character is written. Use the mmCIF output (-w m) for this structure.\n", chain);
	}
	if (!warned_coord && (x <= -999.9995 || x >= 9999.9995 || y <= -999.9995 || y >= 9999.9995 || z <= -999.9995 || z >= 9999.9995))
	{
		warned_coord = 1;
		fprintf(stderr, "! PDB output: coordinates (%.3f %.3f %.3f) do not fit the PDB format, the columns of the file are shifted. Use the mmCIF output (-w m) for this structure.\n", x, y, z);
	}

	status = fprintf(f, "%-6s%5s %4s%c%-4s%c%4s%c   %8.3f%8.3f%8.3f%6.2f%6.2f          %2s%2s\n",
					 rec_name, id_buf, atom_name, alt_loc, res_name, chain_buf,
					 res_id_buf, insert_buf, x, y, z, finalabpa, bfactor, symbol, charge_buf);

}

/**
   ## FUNCTION: 
	write_pqr_atom_line
  
   ## SPECIFICATION: 
	Write an atom in pqr format.
	
	COLUMNS      DATA TYPE        FIELD      DEFINITION
	
	1 -  6      Record name      "ATOM    "
	7 - 11      Integer          serial     Atom serial number.
	13 - 16      Atom             name       Atom name.
	17           Character        altLoc     Alternate location indicator.
	18 - 20      Residue name     resName    Residue name.
	22           Character        chainID    Chain identifier.
	23 - 26      Integer          resSeq     Residue sequence number.
	27           AChar            iCode      Code for insertion of residues.
	31 - 38      Real(8.3)        x          Orthogonal coordinates for X in 
											 Angstroms
	39 - 46      Real(8.3)        y          Orthogonal coordinates for Y in 
											 Angstroms
	47 - 54      Real(8.3)        z          Orthogonal coordinates for Z in 
											 Angstroms
						 charge
						 vdw radius
  
   ## PARAMETRES:
  
   ## RETURN:
  
*/
void write_pqr_atom_line(FILE *f, const char *rec_name, int id, const char *atom_name,
						 char alt_loc, const char *res_name, const char *chain,
						 int res_id, const char insert, float x, float y, float z, float charge,
						 float radius)
{
	/* Example of pdb record: */
	/* Position:          1         2         3         4         5         6 */
	/* Position: 123456789012345678901234567890123456789012345678901234567890 */
	/* Record:   ATOM    145  N   VAL A  25      32.433  16.336  57.540  1.00 */

	/* Position: 6         7         8 */
	/* Position: 012345678901234567890 */
	/* Record:   0 11.92           N   */

	int status;
	char id_buf[7] = "*****",
		res_id_buf[6] = "****";
	/* 		 charge_buf[3] ; */

	/* Numbers that do not fit the columns are left as stars */
	if (id > -10000 && id < 100000)
		snprintf(id_buf, sizeof(id_buf), "%5d", id);
	else if (id >= 100000 && id <= 0xfffff)
		snprintf(id_buf, sizeof(id_buf), "%05x", id);

	if (res_id > -1000 && res_id < 10000)
		snprintf(res_id_buf, sizeof(res_id_buf), "%4d", res_id);
	else if (res_id >= 10000 && res_id < 65536)
		snprintf(res_id_buf, sizeof(res_id_buf), "%04x", res_id);

	alt_loc = (alt_loc == '\0') ? ' ' : alt_loc;

	/* 	if(charge == -1) { 
 		charge_buf[0] = charge_buf[1] = ' ' ;
 		charge_buf[2] = '\0' ;
 	}
 	else sprintf(charge_buf, "%2d", charge) ;
*/

	//printf("i%s \t",chain);
	status = fprintf(f, "%-6s%5s %4s%c%-4s%s%4s%c   %8.3f%8.3f%8.3f  %6.2f   %6.2f\n",
					 rec_name, id_buf, atom_name, alt_loc, res_name, chain,
					 res_id_buf, insert, x, y, z, charge, radius);
}

/**
   ## FUNCTION:
	write_mmcif_atom_line

   ## SPECIFICATION:
	Write an atom as a row of the _atom_site loop (see atomSiteHeader in
	writepocket.c). As in write_pdb_atom_line, the occupancy column holds the
	ABPA probability of the atom (0 when it has none) and the B-factor column
	(_atom_site.B_iso_or_equiv) holds the bfactor argument, for which the
	callers pass a0; the occ argument is not written.
*/
void write_mmcif_atom_line(FILE *f, const char rec_name[], int id, const char atom_name[],
						   char alt_loc, const char res_name[], const char chain[],
						   int res_id, const char label_asym_id[],int label_seq_id, char insert, float x, float y, float z, float occ,
						   float bfactor, int abpa, const char *symbol, int charge, float abpa_prob)
{
	int status = 0;
	char charge_buf[3] = "  \0";

	alt_loc = (alt_loc == '\0' || (alt_loc == ' '))  ? '?' : alt_loc;
	insert = (insert == '\0' || insert==' ') ? '?' : insert;

	if (charge == -1)
		sprintf(charge_buf, " 0");
	else
		sprintf(charge_buf, "%2d", charge);

	float finalabpa = 0.0;
	if (abpa)
		finalabpa = abpa_prob;

	status = fprintf(f, "%-7s %-6d %3s %4s %c %4s %6s %d %c %8.3f %8.3f %8.3f %6.2f %6.2f %2s %d %s\n",
					 rec_name, id, symbol, atom_name,alt_loc, res_name, label_asym_id, label_seq_id,insert, x, y, z, finalabpa, bfactor, charge_buf, res_id,chain);

}

