import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# Configuration de l'application
st.set_page_config(
    page_title="GetAround",
    page_icon="🚗",
    layout="wide"
)

# Barre latérale
st.sidebar.title("Tableau de bord GetAround")
pages = [
    "Contexte & Objectifs",
    "Analyse globale",
    "Analyse des retards",
    "Impact des seuils",
    "Recommandations"
]
page = st.sidebar.radio("Navigation", pages, label_visibility="collapsed")


# Chargement des données
@st.cache_data(ttl=3600)
def load_data():
    data = pd.read_excel("https://full-stack-assets.s3.eu-west-3.amazonaws.com/Deployment/get_around_delay_analysis.xlsx")
    for col in ['rental_id', 'car_id', 'previous_ended_rental_id']:
        data[col] = data[col].astype('object')
        data.loc[(data['state'] == 'ended') & 
                 (data['delay_at_checkout_in_minutes'].isna()), 'delay_at_checkout_in_minutes'] = 0
        data.loc[(data['state'] == 'canceled') & (data['delay_at_checkout_in_minutes'].notna()), 
                  'delay_at_checkout_in_minutes'] = np.nan
        data.loc[data['delay_at_checkout_in_minutes']<0, 'delay_at_checkout_in_minutes'] = 0
        data.loc[data['delay_at_checkout_in_minutes'] <= 0, 'is_late'] = False
        data.loc[data['delay_at_checkout_in_minutes'] > 0, 'is_late'] = True
    return data

data = load_data()

late = data[data['is_late']==True].drop(columns='is_late').reset_index(drop=True)
late = pd.merge(left=late[['rental_id', 'checkin_type', 'delay_at_checkout_in_minutes']],
                right=data[['state', 'previous_ended_rental_id', 'time_delta_with_previous_rental_in_minutes']],
                how='left',
                left_on='rental_id',
                right_on='previous_ended_rental_id') \
                    .drop(columns=['rental_id', 'previous_ended_rental_id']) \
                        .rename(columns={'state':'next_state',
                                         'time_delta_with_previous_rental_in_minutes':'time_delta_with_next_rental_in_minutes'})
late['next_is_impacted'] = np.where(late['time_delta_with_next_rental_in_minutes'] < late['delay_at_checkout_in_minutes'], 
                                    True, False)
late['late'] = late['time_delta_with_next_rental_in_minutes'] - late['delay_at_checkout_in_minutes']
late.loc[late['next_is_impacted']==False, 'late'] = np.nan
late['late'] = late['late'].abs()

# Contexte & Objectifs
if page == pages[0]:
    st.title("Contexte & Objectifs")
    st.markdown("""
    **GetAround** est le Airbnb des voitures, avec +5M d’utilisateurs et 20 000 voitures dans le monde.
    
    Avec Getaround, les conducteurs réservent des voitures pour une durée déterminée, allant d'une heure à plusieurs 
    jours.
    <br>
    Ils sont censés restituer la voiture à l'heure, mais il arrive parfois que des conducteurs soient en retard
    à la restitution.
    <br>
    L'enregistrement et le départ des locations peuvent s'effectuer selon trois flux distincts :
     - Mobile : le conducteur et le propriétaire se rencontrent et signent tous deux le contrat de location sur le smartphone du propriétaire
     - Connect : le conducteur ne rencontre pas le propriétaire et ouvre la voiture avec son smartphone
     - Contrat papier (négligeable)
    <br><br>
    
    **Objectifs du projet :**
    - Comprendre les retards et leurs impacts.
    - Estimer le seuil minimal entre deux locations.
    - Aider à décider si ce seuil doit s’appliquer à toutes les voitures ou seulement aux voitures connectées.
    
    Cette étude s’appuie sur plus de **21 000 données collectées en 2017**.
    """, unsafe_allow_html=True)

# Analyse globale
elif page == pages[1]:
    st.title("Analyse globale des locations")
    
    col1, col2 = st.columns(2)

    with col1:
        st.metric("Nombre total de locations", data.shape[0])

    with col2:
        st.metric("Nombre de véhicules", data['car_id'].nunique())
        
    # Pourcentage des véhicules loués plus d’une fois
    car_count = data['car_id'].value_counts().reset_index()
    rate = round(100 * car_count[car_count['count'] > 1].shape[0] / car_count.shape[0])
    st.metric("Véhicules loués plus d’une fois",  f"{rate}%")
    
    st.metric("Nombre de locations dont on connait la précédente location", data['previous_ended_rental_id'].count())
        
    col_type, spacer, col_state = st.columns([1, 0.2, 1])

    with col_type:
        fig_type = px.pie(data, names='checkin_type', 
                          title="Types d'enregistrement",
                          height=400)
        st.plotly_chart(fig_type, use_container_width=True)
        
    with col_state:
        fig_state = px.pie(data, names='state', 
                           title="Etats",
                           height=400)
        st.plotly_chart(fig_state, use_container_width=True)

    
    # Délai entre 2 locations
    fig_delta = px.histogram(data, x='time_delta_with_previous_rental_in_minutes', 
                             marginal="box",
                             title="Délai entre 2 locations",
                             height=400)
    fig_delta.update_layout(margin=dict(l=10, r=50, t=40, b=40),
                            xaxis_title="Délai avec la location précédente (en minutes)",
                            yaxis_title="Nombre de locations")
    st.plotly_chart(fig_delta, use_container_width=True)
    

# Analyse des retards
elif page == pages[2]:
    st.title("Analyse des retards")
    
    
    st.markdown(f"""
    Nombre de locations analysées : **{data[data['state']=='ended'].shape[0]}**
    """)
    st.markdown(f"""
    Nombre de retard : **{late.shape[0]}**
    """)
    
    st.metric("Fréquence des retard (%)", f"{late.shape[0] / data[data['state']=='ended'].shape[0] * 100:.1f}%")
    st.metric("Retard moyen (min)", f"{late['delay_at_checkout_in_minutes'].mean():.1f}")
    
    st.markdown(f"""
    ##### Distribution des retards (Inf à 300 mn)
    """)

    col_late, col_late_check = st.columns(2)
    
    with col_late:
        fig_delay = px.histogram(late[late['delay_at_checkout_in_minutes']<300], 
                           x='delay_at_checkout_in_minutes', 
                           height=300)
        fig_delay.update_layout(xaxis_title="Retards (en minutes)",
                                yaxis_title="Nombre de retards")
        st.plotly_chart(fig_delay, use_container_width=True)
        
    with col_late_check:
        fig_delay = px.box(late[late['delay_at_checkout_in_minutes']<300], 
                           y='delay_at_checkout_in_minutes', 
                           x='checkin_type', 
                           height=300)
        fig_delay.update_layout(yaxis_title="Retards (en minutes)",
                                xaxis_title="Type d'enregistrement")
        st.plotly_chart(fig_delay, use_container_width=True)

    
    st.markdown(f"""
    Retard impactant : **{late[late['next_is_impacted']==True].shape[0]}**
    """)
    
    fig_impact = px.pie(late, 'next_is_impacted', title='Location suivante impactée par le retard', height=400)
    st.plotly_chart(fig_impact, use_container_width=True)
    
    next_state = late[late['next_is_impacted']==True].groupby('checkin_type')['next_state'].value_counts(normalize=True).reset_index()

    fig_impact_state = go.Figure()
    # connect
    fig_impact_state.add_trace(go.Pie(
        labels=next_state[next_state['checkin_type'] == 'connect']['next_state'],
        values=next_state[next_state['checkin_type'] == 'connect']['proportion'],
        name='Connect',
        domain=dict(x=[0, 0.47]),  
        title="Connect"
    ))
    # mobile
    fig_impact_state.add_trace(go.Pie(
        labels=next_state[next_state['checkin_type'] == 'mobile']['next_state'],
        values=next_state[next_state['checkin_type'] == 'mobile']['proportion'],
        name='Mobile',
        domain=dict(x=[0.53, 1]),  
        title="Mobile"
    ))
    fig_impact_state.update_layout(
        title_text="Impact des retards selon les flux",
        showlegend=True
    )
    st.plotly_chart(fig_impact_state, use_container_width=True)
        
    

# Impact des seuils
elif page == pages[3]:
    st.title("Impact des seuils sur les locations")
    
    # seuils
    threshold = st.sidebar.slider("Sélectionnez le seuil de délai minimal (minutes)", 0, 240, 60, step=10)
    st.subheader("Impact par type de check-in")
    
    #type = st.sidebar.selectbox("checkin type", ["Tous", "Connect", "Mobile"])
    
    
    col_all, col_connect, col_mobile = st.columns(3)
    
    def impact(filtered_data, filtered_late):
        affected_car = filtered_data[filtered_data['time_delta_with_previous_rental_in_minutes'] < threshold].shape[0]
        rate_affected_car = round(100*affected_car/len(data), 1)
        resolved = filtered_late[filtered_late['late'] <= threshold].shape[0]
        rate_resolved = round(100*resolved/len(late), 1)
        canceled_resolved = filtered_late[(filtered_late['late'] <= threshold) & 
                                          (filtered_late['next_state']=='canceled')].shape[0]
        rate_canceled_resolved = round(100*canceled_resolved/len(late[late['next_state']=='canceled']), 1)
        affected_revenue = round(100 * (affected_car - canceled_resolved) / len(data), 1)
        st.metric("Locations affectées", f"{rate_affected_car}%", delta=f"{-affected_car} loc")
        st.metric("Retards résolus", f"{rate_resolved}%", delta=f"{resolved} loc")
        st.metric("Annulations résolues", f"{rate_canceled_resolved}%", delta=f"{canceled_resolved} loc")
        st.metric("Perte de revenus", f"{affected_revenue}%")
        
    # Tous types
    with col_all:
        st.markdown("### Tous types")
        filtered_data = data
        filtered_late = late
        impact(filtered_data, filtered_late)
        
    # Connect
    with col_connect:
        st.markdown("### Connect")
        filtered_data = data[data['checkin_type'] == 'connect']
        filtered_late = late[late['checkin_type'] == 'connect']
        impact(filtered_data, filtered_late)

    # Mobile
    with col_mobile:
        st.markdown("### Mobile")
        filtered_data = data[data['checkin_type'] == 'mobile']
        filtered_late = late[late['checkin_type'] == 'mobile']
        impact(filtered_data, filtered_late)


# Page 5 : Recommandations
elif page == pages[4]:
    st.title("Recommandations")
    st.markdown("""
    ✅ **Seuil recommandé :** 60 minutes  
    - Réduit les retards critiques tout en minimisant la perte de revenus.

    ✅ **Portée recommandée :** Voitures connectées uniquement  
    - Les flux connectés sont les plus sensibles aux annulations.
    
    ✅ **Impact attendu :**  
    - Moins d’annulations.
    - Satisfaction améliorée.
    - Revenus légèrement impactés mais meilleure expérience globale.

    """)


