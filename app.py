from gc import get_debug
from itertools import count

from flask import Flask, flash, render_template, redirect, request, g, session
from pymysql import cursors, connect

app = Flask(__name__)
app.secret_key = '0teEr9wWrpqUm@eV'


def get_db():
    if 'db' not in g:
        g.db = connect(
            host="skidb",
            user="skis",
            password="type_ski",
            database="skis",
            charset='utf8mb4',
            cursorclass=cursors.DictCursor,
        )
    return g.db


@app.route("/", methods=["GET"])
def show_layout():
    return render_template('layout.html')


@app.route("/type-ski/show", methods=["GET"])
def show_type_ski():
    cursor = get_db().cursor()
    cursor.execute(
        '''
        SELECT type_ski.libelle_type, type_ski.id, COUNT(skis.id) AS nombre_skis
        FROM type_ski
        LEFT JOIN skis ON skis.type_ski_id = type_ski.id
        GROUP BY type_ski.libelle_type, type_ski.id
        ORDER BY type_ski.libelle_type;
        ''',
    )
    type_ski = cursor.fetchall()
    return render_template('type_ski/show_type_ski.html', type_ski=type_ski)


@app.route("/type-ski/add", methods=["GET"])
def add_type_ski():
    return render_template('type_ski/add_type_ski.html')


@app.route("/type-ski/add", methods=["POST"])
def valid_add_type_ski():
    cursor = get_db().cursor()
    cursor.execute(
        '''
        INSERT INTO type_ski(libelle_type)
        VALUES (%s)
        ''',
        (request.form.get('libelle_type'),),
    )
    get_db().commit()
    message = 'Type de ski ajouté - libellé : ' + str(request.form.get('libelle_type'))
    flash(message, 'success')
    return redirect('/type-ski/show')


# Si le type contient des skis
#   Afficher un template permettant de suprimmer des skis
#   Au clic sur le bouton supprimer d'un ski
#
# Sinon
#   Supprimer le type
#   Rediriger vers le show
@app.route("/type-ski/delete", methods=["GET"])
def delete_type_ski():
    id_type_ski = request.args.get('id', type=int)
    cursor = get_db().cursor()
    cursor.execute(
        '''
        SELECT *
        FROM skis
        WHERE type_ski_id = %s
        ''', (id_type_ski,)
    )
    skis = cursor.fetchall()
    if len(skis) > 0:
        cursor.execute(
            '''
            SELECT *
            FROM type_ski
            WHERE id = %s
            ''', (id_type_ski,)
        )
        type_ski = cursor.fetchone()
        return render_template('type_ski/delete_type_ski.html', skis=skis, type_ski=type_ski)
    else:
        cursor.execute(
            '''
            DELETE
            FROM type_ski
            WHERE id = %s
         ''',
        (id_type_ski,)
        )
        get_db().commit()
        message = 'Suppression d\'un type de ski (id : ' + str(id_type_ski) + ')'
        flash(message, 'danger')
        return redirect('/type-ski/show')


@app.route("/type-ski/edit", methods=["GET"])
def edit_type_ski():
    id_type_ski = request.args.get('id', type=int)
    cursor = get_db().cursor()
    cursor.execute(
        '''
        SELECT *
        FROM type_ski
        WHERE id = %s
        ''', (id_type_ski,),
    )
    type_ski = cursor.fetchone()
    return render_template('type_ski/edit_type_ski.html', type_ski=type_ski)


@app.route("/type-ski/edit", methods=["POST"])
def valid_edit_type_ski():
    id_type_ski = request.form.get('id', type=int)
    cursor = get_db().cursor()
    cursor.execute(
        '''
        UPDATE type_ski
        SET libelle_type = %s
        WHERE id = %s
        ''', (request.form.get('libelle_type'), id_type_ski),
    )
    get_db().commit()
    message = (
        'Type de ski modifié - libellé : ' + str(
        request.form.get('libelle_type'),
    ) + ' (id : ' + str(
        id_type_ski,
    ) + ')'
    )
    flash(message, 'success')
    return redirect('/type-ski/show')


@app.route("/ski/show", methods=["GET"])
def show_ski():
    cursor = get_db().cursor()
    cursor.execute(
        '''
        SELECT s.*, ts.libelle_type
        FROM skis s
        LEFT JOIN type_ski ts ON ts.id = s.type_ski_id
        ORDER BY s.modele_ski
        ''',
    )
    skis = cursor.fetchall()
    return render_template('ski/show_ski.html', skis=skis)


@app.route("/ski/add", methods=["GET"])
def add_ski():
    cursor = get_db().cursor()
    cursor.execute(
        '''
        SELECT *
        FROM type_ski
        ORDER BY libelle_type
        ''',
    )
    types_ski = cursor.fetchall()
    return render_template('ski/add_ski.html', types_ski=types_ski)


@app.route("/ski/add", methods=["POST"])
def valid_add_ski():
    cursor = get_db().cursor()
    model_ski = request.form.get('modele_ski')
    date_achat = request.form.get('date_achat')
    etat = request.form.get('etat')
    prix_achat = request.form.get('prix_achat')
    prix_location = request.form.get('prix_location')
    taille = request.form.get('taille')
    type_ski = request.form.getlist('type_ski_id')
    image_ski = request.form.get('imageSki')
    cursor.execute(
        '''
        INSERT INTO skis (modele_ski, date_achat, etat, prix_achat, prix_location, taille, type_ski_id, image_ski) 
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s);
        ''',
        (
            model_ski,
            date_achat,
            etat,
            prix_achat,
            prix_location,
            taille,
            type_ski,
            image_ski,
        ),
    )
    get_db().commit()
    message = (
        'Modèle de ski ajouté - modèle : ' + str(
        request.form.get('modele_ski'),
    ) + ' , type de ski : ' + str(
        request.form.get('type_ski_id'),
    ) + ' , date d\'achat : ' + str(
        request.form.get('date_achat'),
    ) + ' , état : ' + str(request.form.get('etat')) + ' , prix d\'achat : ' + str(
        request.form.get('prix_achat'),
    ) + ' , prix de location : ' + str(
        request.form.get('prix_location'),
    ) + ' , taille : ' + str(request.form.get('taille')) + ' , image : ' + str(
        request.form.get('imageSki'),
    )
    )
    flash(message, 'success')
    return redirect('/ski/show')


@app.route("/ski/delete", methods=["GET"])
def delete_ski():
    id_ski = request.args.get('id', type=int)
    id_type_ski = request.args.get('type_ski', type=int)
    cursor = get_db().cursor()
    cursor.execute(
        '''
        DELETE
        FROM skis
        WHERE id = %s
        ''', (id_ski,),
    )
    get_db().commit()
    message = 'Suppression d\'un modèle de ski (id : ' + str(id_ski) + ')'
    flash(message, 'danger')
    if(id_type_ski):
        return redirect(f"/type-ski/delete?id={id_type_ski}")
    else:
        return redirect('/ski/show')


@app.route("/ski/edit", methods=["GET"])
def edit_ski():
    id_ski = request.args.get('id', type=int)
    cursor = get_db().cursor()
    cursor.execute(
        '''
        SELECT *
        FROM skis
        WHERE id = %s
        ''', (id_ski,),
    )
    ski = cursor.fetchone()
    cursor.execute(
        '''
        SELECT *
        FROM type_ski
        ORDER BY libelle_type
        ''',
    )
    types_ski = cursor.fetchall()
    return render_template('ski/edit_ski.html', ski=ski, types_ski=types_ski)


@app.route("/ski/edit", methods=["POST"])
def valid_edit_ski():
    id_ski = request.form.get('id', type=int)
    cursor = get_db().cursor()
    model_ski = request.form.get('modele_ski')
    date_achat = request.form.get('date_achat')
    etat = request.form.get('etat')
    prix_achat = request.form.get('prix_achat')
    prix_location = request.form.get('prix_location')
    taille = request.form.get('taille')
    type_ski = request.form.getlist('type_ski_id')
    image_ski = request.form.get('imageSki')
    cursor.execute(
        '''
        UPDATE skis 
        SET 
            modele_ski = %s,
            date_achat = %s,
            etat = %s,
            prix_achat = %s,
            prix_location = %s,
            taille = %s,
            type_ski_id = %s,
            image_ski = %s
        WHERE id = %s
        ''', (model_ski, date_achat, etat, prix_achat, prix_location, taille, type_ski, image_ski, id_ski),
    )
    get_db().commit()
    message = (
        'Modèle de ski modifié - modèle : ' + str(
        request.form.get('modele_ski'),
    ) + ' , type de ski : ' + str(
        request.form.get('type_ski_id'),
    ) + ' , date d\'achat : ' + str(
        request.form.get('date_achat'),
    ) + ' , état : ' + str(request.form.get('etat')) + ' , prix d\'achat : ' + str(
        request.form.get('prix_achat'),
    ) + ' , prix de location : ' + str(
        request.form.get('prix_location'),
    ) + ' , taille : ' + str(request.form.get('taille')) + ' , image : ' + str(
        request.form.get('imageSki'),
    ) + ' (id : ' + str(request.form.get('id')) + ')'
    )
    flash(message, 'success')
    return redirect('/ski/show')


@app.route("/ski/filtre", methods=["GET"])
def filtre_ski():
    conditions = []
    params = []
    if 'filter_word' in session:
        conditions.append("modele_ski LIKE %s")
        params.append(f"%{session['filter_word']}%")
    if 'min_price' in session:
        conditions.append("prix_achat >= %s")
        params.append(session['min_price'])
    if 'max_price' in session:
        conditions.append("prix_achat <= %s")
        params.append(session['max_price'])
    if 'filter_types' in session:
        filter_type_sql = 'type_ski_id IN ('
        filter_size = len(session['filter_types'])
        for i in range(filter_size-1):
            filter_type_sql+='%s ,'
            params.append(session['filter_types'][i])
        filter_type_sql += '%s'
        params.append(session['filter_types'][filter_size-1])
        filter_type_sql+=')'
        conditions.append(filter_type_sql)
    sql = '''
          SELECT *, type_ski.libelle_type
          FROM skis
          LEFT JOIN type_ski ON skis.type_ski_id = type_ski.id
          '''
    if conditions:
        sql += " WHERE " + " AND ".join(conditions)
    sql += ' ORDER BY skis.modele_ski;'
    print(sql)
    cursor = get_db().cursor()
    cursor.execute(sql, params)
    skis = cursor.fetchall()
    cursor.execute(
        '''
        SELECT *
        FROM type_ski
        ORDER BY libelle_type;
        '''
    )
    types_ski = cursor.fetchall()
    return render_template(
        'ski/front_ski_filtre_show.html',
        skis=skis,
        types_ski=types_ski,
    )


@app.route('/ski/filtre', methods=['POST'])
def filtre_article_valid():
    filter_word = request.form.get('filter_word')
    min_price = request.form.get('min_price', type=int)
    max_price = request.form.get('max_price', type=int)
    filter_types = request.form.getlist('filter_types')
    if filter_word or filter_word == "":
        if len(filter_word) > 1 :
            session["filter_word"] = filter_word
        elif len(filter_word) == 1 :
            flash('Votre recherche doit contenir au moins 2 caractères', 'danger')
        else:
            session.pop('filter_word', None)
    session.pop('min_price', None)
    session.pop('max_price', None)
    if min_price or max_price:
        if min_price and max_price :
            if min_price <= max_price:
                session["min_price"] = min_price
                session["max_price"] = max_price
            else:
                flash('Le prix min doit être inférieur au prix max', 'danger')
        elif min_price:
            session["min_price"] = min_price
        else:
            session["max_price"] = max_price
    if filter_types and filter_types != []:
        session["filter_types"] = filter_types
    return redirect('/ski/filtre')

@app.route('/ski/filtre/suppr', methods=['GET'])
def ski_filtre_suppr():
    session.pop('filter_word',None)
    session.pop('filter_types',None)
    session.pop('min_price',None)
    session.pop('max_price',None)
    return redirect('/ski/filtre')

@app.route('/ski/etat', methods=['GET'])
def etat_ski():
    cursor = get_db().cursor()
    cursor.execute(
        '''
        SELECT COUNT(*) nombre_skis, SUM(prix_achat) AS prix_achat_total
        FROM skis
        '''
    )
    stock = cursor.fetchone()
    cursor.execute(
        '''
        SELECT type_ski.id, libelle_type, SUM(prix_achat) cout_stock, SUM(prix_location) cout_stock_location, COUNT(*) nombre_skis 
        FROM type_ski
        LEFT JOIN skis ON skis.type_ski_id = type_ski.id
        GROUP BY  type_ski.id, libelle_type
        ORDER BY libelle_type;
        '''
    )
    types_ski = cursor.fetchall()
    return render_template(
        'ski/etat.html',
        stock=stock,
        types_ski=types_ski,
    )
