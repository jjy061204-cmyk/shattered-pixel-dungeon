/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 테이밍 캡슐 창: 동료 목록 → 동료 정보(능력치·기술) → 꺼내기·들이기, 기술 가르치기, 놓아주기
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.watabou.noosa.Image;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class WndTamer extends WndOptions {

	//WndOptions 는 생성자 안에서 단추를 만들므로, 단추 정보는 생성 전에 정적 칸에 담아 둠
	private static TamingCapsule sCap;
	private static ArrayList<Mob> sList;
	private static boolean sCapture;

	private final TamingCapsule cap;
	private final ArrayList<Mob> list;
	private final boolean capture;

	public WndTamer( TamingCapsule cap ){
		super( new ItemSprite( prepare( cap ) ), Messages.titleCase( cap.name() ) + "  " + cap.count() + "/" + cap.slots(),
				summary( cap ), labels( cap ) );
		this.cap = sCap; this.list = sList; this.capture = sCapture;
	}

	private static TamingCapsule prepare( TamingCapsule cap ){
		sCap = cap;
		sList = cap.partners();
		TamerPartner.Remnants r = Dungeon.hero.buff( TamerPartner.Remnants.class );
		sCapture = r != null && r.anyVisible() && cap.count() < cap.slots();
		return cap;
	}

	private static String summary( TamingCapsule cap ){
		return Messages.get( WndTamer.class, sList.isEmpty() ? "empty" : "pick" );
	}

	private static String[] labels( TamingCapsule cap ){
		ArrayList<String> l = new ArrayList<>();
		Mob active = TamerPartner.activePartner();
		for (Mob m : sList){
			TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
			String s = Messages.get( WndTamer.class, "row", m.name(), b == null ? 1 : b.level, m.HP, m.HT );
			if (m == active) s += " " + Messages.get( WndTamer.class, "out" );
			else if (!cap.canSummon( m )) s += " " + Messages.get( WndTamer.class, "resting" );
			l.add( s );
		}
		if (sCapture) l.add( Messages.get( WndTamer.class, "capture" ) );
		return l.toArray( new String[0] );
	}

	@Override
	protected boolean hasIcon( int index ){
		return index < sList.size();
	}

	@Override
	protected Image getIcon( int index ){
		CharSprite s = sList.get( index ).sprite();
		s.idle();
		return s;
	}

	@Override
	protected void onSelect( int index ){
		if (index < list.size()){
			showPartner( cap, list.get( index ) );
		} else if (capture){
			cap.execute( Dungeon.hero, TamingCapsule.AC_CAPTURE );
		}
	}

	// ───────────────────────── 동료 정보 ─────────────────────────

	public static String stats( Mob m ){
		TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
		if (b == null) return "";
		//피해·방어 범위는 굴려 보아 어림 (게임의 난수에 영향을 주지 않게 따로 굴림)
		int dmin = Integer.MAX_VALUE, dmax = 0, drmax = 0, acc = 0;
		Random.pushGenerator( 12345 );
		try {
			for (int i = 0; i < 40; i++){
				int d = m.damageRoll();
				dmin = Math.min( dmin, d ); dmax = Math.max( dmax, d );
				drmax = Math.max( drmax, m.drRoll() );
			}
		} catch (Exception e){
			dmin = 0;
		} finally {
			Random.popGenerator();
		}
		try { acc = m.attackSkill( null ); } catch (Exception e){ acc = 10; }
		float mul = b.dmgMul();
		String s = Messages.get( WndTamer.class, "stats",
				m.HP, m.HT,
				Math.round( Math.max( 0, dmin ) * mul ), Math.round( dmax * mul ),
				Math.max( 1, acc + b.accBonus() ),
				Math.max( 0, m.defenseSkill + b.evaBonus() ),
				drmax + b.drBonus(),
				b.level >= TamerPartner.MAX_LEVEL ? "-" : (b.exp + "/" + TamerPartner.expToLevel( b.level )),
				b.tp );
		s += "\n\n" + Messages.get( WndTamer.class, "skills_head", b.skills.size(), TamerPartner.skillSlots( b.level ) );
		if (b.exclusive != null){
			s += "\n_★ " + b.exclusive.title() + "_: " + b.exclusive.desc();
		}
		for (TamerPartner.Skill k : b.skills){
			s += "\n_" + k.title() + "_: " + k.desc();
		}
		if (b.skills.isEmpty() && b.exclusive == null) s += "\n" + Messages.get( WndTamer.class, "no_skills" );
		return s;
	}

	public static void showPartner( final TamingCapsule cap, final Mob m ){
		final TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
		final boolean out = TamerPartner.activePartner() == m;
		CharSprite icon = m.sprite();
		icon.idle();
		GameScene.show( new WndOptions( icon,
				Messages.titleCase( m.name() ) + "  " + Messages.get( WndTamer.class, "lv", b == null ? 1 : b.level ),
				stats( m ),
				out ? Messages.get( WndTamer.class, "recall" ) : Messages.get( WndTamer.class, "summon" ),
				Messages.get( WndTamer.class, "teach" ),
				Messages.get( WndTamer.class, "release" ) ){
			@Override
			protected boolean enabled( int index ){
				if (index == 0) return out || cap.canSummon( m );
				return true;
			}
			@Override
			protected void onSelect( int index ){
				if (index == 0){
					if (out) cap.recall();
					else cap.summon( m );
				} else if (index == 1){
					showTeach( cap, m );
				} else {
					GameScene.show( new WndOptions( Messages.titleCase( m.name() ),
							Messages.get( WndTamer.class, "release_confirm", m.name() ),
							Messages.get( WndTamer.class, "release_yes" ), Messages.get( WndTamer.class, "release_no" ) ){
						@Override
						protected void onSelect( int i ){
							if (i == 0) cap.release( m );
							else showPartner( cap, m );
						}
					} );
				}
			}
		} );
	}

	// ───────────────────────── 기술 가르치기 ─────────────────────────

	public static void showTeach( final TamingCapsule cap, final Mob m ){
		final TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
		if (b == null) return;
		final ArrayList<TamerPartner.Skill> all = TamerPartner.Skill.teachable();
		String[] opts = new String[all.size()];
		for (int i = 0; i < opts.length; i++){
			TamerPartner.Skill s = all.get( i );
			opts[i] = Messages.get( WndTamer.class, b.skills.contains( s ) ? "skill_known" : "skill_row", s.title(), s.minLevel, s.cost );
		}
		CharSprite icon = m.sprite();
		icon.idle();
		GameScene.show( new WndOptions( icon, Messages.get( WndTamer.class, "teach_title", m.name() ),
				Messages.get( WndTamer.class, "teach_desc", b.tp, b.skills.size(), TamerPartner.skillSlots( b.level ) ), opts ){
			@Override
			protected boolean enabled( int index ){
				TamerPartner.Skill s = all.get( index );
				return !b.skills.contains( s ) && b.level >= s.minLevel && b.tp >= s.cost;
			}
			@Override
			protected boolean hasInfo( int index ){
				return true;
			}
			@Override
			protected void onInfo( int index ){
				TamerPartner.Skill s = all.get( index );
				GameScene.show( new WndTitledMessage( new ItemSprite( cap ), Messages.titleCase( s.title() ),
						s.desc() + "\n\n" + Messages.get( WndTamer.class, "skill_need", s.minLevel, s.cost ) ) );
			}
			@Override
			protected void onSelect( int index ){
				final TamerPartner.Skill s = all.get( index );
				if (b.skills.size() < TamerPartner.skillSlots( b.level )){
					cap.teach( m, s, null );
					showPartner( cap, m );
					return;
				}
				//기술 칸이 차 있으면 잊을 기술을 고름
				final ArrayList<TamerPartner.Skill> cur = new ArrayList<>( b.skills );
				String[] names = new String[cur.size() + 1];
				for (int i = 0; i < cur.size(); i++) names[i] = Messages.get( WndTamer.class, "forget", cur.get( i ).title() );
				names[cur.size()] = Messages.get( WndTamer.class, "release_no" );
				GameScene.show( new WndOptions( Messages.titleCase( s.title() ),
						Messages.get( WndTamer.class, "replace_desc", m.name() ), names ){
					@Override
					protected void onSelect( int i ){
						if (i < cur.size()) cap.teach( m, s, cur.get( i ) );
						showPartner( cap, m );
					}
				} );
			}
		} );
	}
}
