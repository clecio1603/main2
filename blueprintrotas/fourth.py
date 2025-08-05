from flask import Blueprint, send_file, send_from_directory, current_app, session, redirect, url_for, render_template, request, render_template_string, jsonify # type: ignore
import sys
import os
import pyotp  

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'supportpython')))

sk = "GZRTONRWG5QTOYJTMFRGMOJRGM3WIZJQ"  # Substitua pelo seu código secreto correto// eproc ricardo
sk2 = 'HBSDGNJWGY3TENRVHBRGENBYGFRGKOBS' #eproc edson
sk3 = 'GJSDQYLCMQ4DKMLBGNSDIZRRGUYGEZJT' #trf6 ricardo
sk4 = "K43TIZT2MJXTSTBSJAZTGRL2OZJTE3LZ" #Tj Roraima Edson (NÃO FUNCIONA)
sk5 = "K43TIZT2MJXTSTBSJAZTGRL2OZJTE3LZ" # Ricardo TJRR
sk8 = "MFTDANTEGA2DONTDGM3TKMLCMI4DGYRT" #TRF6 Rafael -
sk7 = "MI4GIMZUGI3TGOBSMVSTGNJUG44WIZLG" #rafael trf4
fourth_bp = Blueprint('fourth', __name__)

@fourth_bp.route('/keyauth', methods=['GET'])
def keyauth():
    cachex = current_app.cache
    #if 'nome' in session:
    if True == True:
        totp = pyotp.TOTP(sk) #eproc ricardo
        toto = pyotp.TOTP(sk2) #eproc Edson     
        toto2 = pyotp.TOTP(sk3) #trf6 ricardo
        toto3 = pyotp.TOTP(sk4) #Tj Roraima
        toto4 = pyotp.TOTP(sk5) #Ricardo TJRR
        toto8 = pyotp.TOTP(sk8) #TRF6 Rafael 
        toto7 = pyotp.TOTP(sk7) #rafael trf4
        """
        print(totp)
        return f'''edson {totp.now()}
        ricardo {toto.now()}
        '''
        """
        return render_template('authkey/authkeypage.html',
                               codigo1 = toto.now(), codigo2 = totp.now(),codigo3 = toto2.now(),codigo4 = toto3.now(),codigo5 = toto4.now(),codigo8=toto8.now(),
                               codigo7 = toto7.now())
    else:
        return redirect(url_for('login'))

@fourth_bp.route('/get_codigos')
def get_codigos():
    totp = pyotp.TOTP(sk) #eproc ricardo
    toto = pyotp.TOTP(sk2) #eproc Edson  
    toto2 = pyotp.TOTP(sk3) #trf6 ricardo
    toto4 = pyotp.TOTP(sk4)
    toto5 = pyotp.TOTP(sk5) #Ricardo TJRR
    toto8 = pyotp.TOTP(sk8) #TRF6 Rafael 
    toto7 = pyotp.TOTP(sk7) #rafael trf4
    # Substitua pela lógica real de obtenção dos códigos
    codigo1 = toto.now()
    codigo2 = totp.now()
    codigo3 = toto2.now()
    codigo4 = toto4.now()
    codigo5 = toto5.now()
    codigo8 = toto8.now()
    codigo7 = toto7.now()
    return jsonify({"codigo1": codigo1, "codigo2": codigo2,"codigo3":codigo3,"codigo4":codigo4,"codigo5":codigo5,"codigo6":codigo8,"codigo7":codigo7})
